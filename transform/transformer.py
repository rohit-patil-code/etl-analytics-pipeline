import pandas as pd
import numpy as np
from typing import List, Dict, Any
from config.settings import EXPORT_DATA_DIR, PROCESSED_DATA_DIR
from utils.logger import logger

class DataTransformer:
    def transform(self, sales_df: pd.DataFrame, api_products: List[Dict[str, Any]]) -> dict:
        """
        Executes complete data transformation workflow: deduplication, null handling,
        type conversion, merging with API product data, and aggregate calculations.
        """
        logger.info("Starting data transformation pipeline...")
        
        # 1. Normalize Column Names
        sales_df.columns = [c.strip().lower() for c in sales_df.columns]
        
        # 2. Remove Duplicates based on transaction_id
        initial_rows = len(sales_df)
        sales_df = sales_df.drop_duplicates(subset=["transaction_id"]).copy()
        deduped_rows = len(sales_df)
        if initial_rows - deduped_rows > 0:
            logger.info(f"Removed {initial_rows - deduped_rows} duplicate rows.")

        # 3. Handle Missing/Null Values & Convert Data Types safely
        sales_df["quantity"] = pd.to_numeric(sales_df["quantity"], errors="coerce").fillna(1).astype(int)
        sales_df["price"] = pd.to_numeric(sales_df["price"], errors="coerce").fillna(0.0).astype(float)
        sales_df["transaction_date"] = sales_df["transaction_date"].fillna("1970-01-01")

        # 4. Calculate total amount per row
        sales_df["total_amount"] = (sales_df["price"] * sales_df["quantity"]).round(2)

        # 5. Process API Products Catalog into a DataFrame
        products_df = pd.DataFrame(api_products)
        if not products_df.empty:
            # Keep relevant fields and map column names to prevent conflicts
            products_df = products_df[["id", "title", "category"]].copy()
            products_df.rename(columns={
                "id": "product_id",
                "title": "product_title",
                "category": "product_category"
            }, inplace=True)
            
            # Normalize product_id for clean join
            products_df["product_id"] = pd.to_numeric(products_df["product_id"], errors="coerce").astype(int)
            sales_df["product_id"] = pd.to_numeric(sales_df["product_id"], errors="coerce").astype(int)

            # Merge datasets on product_id using left join to keep all valid sales
            merged_df = pd.merge(sales_df, products_df, on="product_id", how="left")
        else:
            logger.warning("Products catalog is empty. Populating default product dimensions.")
            merged_df = sales_df.copy()
            merged_df["product_title"] = "Unknown Product"
            merged_df["product_category"] = "Unknown Category"

        # Handle unmatched left joins
        merged_df["product_title"] = merged_df["product_title"].fillna("Unknown Product")
        merged_df["product_category"] = merged_df["product_category"].fillna("Unknown Category")

        # 6. Aggregate metrics for reporting
        total_revenue = merged_df["total_amount"].sum()
        total_units = merged_df["quantity"].sum()
        category_summary = merged_df.groupby("product_category")["total_amount"].sum().reset_index()

        logger.info(f"Transformation successfully completed. Total final records: {len(merged_df)}")
        logger.info(f"Aggregate insights -> Total Revenue: ${total_revenue:.2f}, Total Units Sold: {total_units}")

        # Save analytical datasets for direct Tableau CSV dashboard integration
        processed_csv_path = EXPORT_DATA_DIR / "analytics_processed_sales.csv"
        category_summary_path = EXPORT_DATA_DIR / "category_revenue_summary.csv"
        
        merged_df.to_csv(processed_csv_path, index=False, encoding="utf-8")
        category_summary.to_csv(category_summary_path, index=False, encoding="utf-8")
        logger.info(f"Exported processed analytical datasets to {EXPORT_DATA_DIR}")

        return {
            "status": "SUCCESS",
            "processed_df": merged_df,
            "metrics": {
                "total_records": len(merged_df),
                "total_revenue": float(total_revenue),
                "total_units": int(total_units),
                "category_summary": category_summary.to_dict(orient="records")
            }
        }
