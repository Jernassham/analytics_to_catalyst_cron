import logging
from datetime import datetime, timezone
import zcatalyst_sdk

from zoho_service.zoho_data_fetch import fetch_zoho_data
from stratus.uploader import upload_to_stratus
from config.settings import VIEW_ID

# --- Logging setup ---
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Silence pymongo's internal chatter (connection pool, heartbeat, topology events)
logging.getLogger("pymongo").setLevel(logging.WARNING)


def handler(cron_details, context):
    try:
        logger.info("Starting Zoho Analytics -> Stratus sync")

        # Initialize Catalyst SDK to access Stratus
        app = zcatalyst_sdk.initialize()

        # Step 1: Fetch data from Zoho Analytics
        data = fetch_zoho_data()
        logger.info("Zoho Analytics data fetched successfully")

        # Step 2: Build the object key for this run
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        object_key = f"due_aging/due_aging_{timestamp}.json"

        # Step 3: Push the fetched data into Stratus
        result = upload_to_stratus(app, data, object_key)
        logger.info(f"Uploaded to Stratus: {object_key} -> {result}")

        context.close_with_success()

    except Exception as e:
        logger.error(f"Sync failed: {e}")
        context.close_with_failure()