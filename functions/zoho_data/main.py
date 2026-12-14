import logging
import time
from datetime import datetime, timezone
import zcatalyst_sdk

from zoho_service.zoho_data_fetch import fetch_zoho_data
from zoho_service.zoho_data_fetch1 import fetch_zoho_data_aqmap
from stratus.uploader import upload_to_stratus

# --- Logging setup ---
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Silence pymongo's internal chatter (connection pool, heartbeat, topology events)
logging.getLogger("pymongo").setLevel(logging.WARNING)


def _row_count(data):
    """Best-effort row count of a Zoho Analytics JSON export, for logging only."""
    if isinstance(data, list):
        return len(data)
    if isinstance(data, dict):
        for key in ("data", "rows"):
            if isinstance(data.get(key), list):
                return len(data[key])
    return "unknown"


def fetch_all():
    """Fetch every dataset from Zoho Analytics.

    Returns a list of (object_key, data) pairs ready for upload to Stratus.
    Shared by the Job handler and local_test.py.
    """
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    results = []

    # Step 1: Due aging view
    data = fetch_zoho_data()
    logger.info(f"Due aging data fetched: {_row_count(data)} rows")
    results.append((f"due_aging/due_aging_{timestamp}.json", data))

    # Step 2: Aquapartner mapping (Aqmap) view
    data = fetch_zoho_data_aqmap()
    logger.info(f"Aqmap data fetched: {_row_count(data)} rows")
    results.append((f"aquapartner_mapping/aquapartner_mapping_{timestamp}.json", data))

    return results


def handler(job_request, context):
    start = time.monotonic()
    try:
        logger.info("Job started: Zoho Analytics -> Stratus sync")
        logger.info(f"Job params: {job_request.get_all_job_params()}")

        # Initialize Catalyst SDK to access Stratus
        app = zcatalyst_sdk.initialize()

        # Fetch from Zoho Analytics, then push each dataset into Stratus
        for object_key, data in fetch_all():
            result = upload_to_stratus(app, data, object_key)
            logger.info(f"Uploaded to Stratus: {object_key} ({_row_count(data)} rows) -> {result}")

        logger.info(f"Job finished successfully in {time.monotonic() - start:.1f}s")
        context.close_with_success()

    except Exception as e:
        logger.exception(f"Job failed after {time.monotonic() - start:.1f}s: {e}")
        context.close_with_failure()
