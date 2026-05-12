import json
import requests
from datetime import datetime
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from config.settings import PRODUCT_API_URL, API_TIMEOUT, API_MAX_RETRIES, API_BACKOFF_FACTOR, RAW_DATA_DIR
from utils.logger import logger

class APIExtractor:
    def __init__(self, api_url: str = PRODUCT_API_URL):
        self.api_url = api_url
        self.session = self._setup_session()

    def _setup_session(self) -> requests.Session:
        """
        Configures a requests Session with robust retry and backoff mechanisms.
        """
        session = requests.Session()
        retry_strategy = Retry(
            total=API_MAX_RETRIES,
            backoff_factor=API_BACKOFF_FACTOR,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        return session

    def extract_products(self) -> dict:
        """
        Fetches products catalog from the REST API.
        Returns a dictionary containing 'data' (parsed JSON list) and 'raw_payload' (raw JSON string).
        """
        logger.info(f"Starting API extraction from endpoint: {self.api_url}")
        try:
            response = self.session.get(self.api_url, timeout=API_TIMEOUT)
            response.raise_for_status()
            
            data = response.json()
            raw_payload = response.text
            
            # Save raw payload locally as audit file
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%m%S")
            file_path = RAW_DATA_DIR / f"api_products_{timestamp}.json"
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(raw_payload)
                
            logger.info(f"Successfully extracted {len(data)} products from API. Raw file saved to {file_path}")
            return {
                "status": "SUCCESS",
                "data": data,
                "raw_payload": raw_payload
            }

        except requests.exceptions.RequestException as e:
            logger.error(f"API Extraction failed after retries: {e}")
            return {
                "status": "FAILED",
                "data": [],
                "raw_payload": json.dumps({"error": str(e)}),
                "error": str(e)
            }
