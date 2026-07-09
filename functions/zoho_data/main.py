import logging
from datetime import datetime, timezone
import zcatalyst_sdk

from zoho_service.zoho_data_fetch import fetch_zoho_data
from stratus.uploader import upload_to_stratus
from config.settings import VIEW_ID

logger = logging.getLogger()

def handler(cron_details, context):
    try:
        logger.info("Starting Zoho Analytics -> Stratus sync")

        # Initialize Catalyst SDK to access Stratus
        app = zcatalyst_sdk.initialize()

        # Step 1: Fetch data from Zoho Analytics
        data = fetch_zoho_data()
        logger.info("Zoho Analytics data fetched successfully")

        # Step 2: Build a unique, timestamped object key for this run
        timestamp = datetime.now(timezone.utc).strftime("%Y_%m_%d")
        object_key = f"due_aging/{timestamp}.json"

        # Step 3: Push the fetched data into Stratus
        result = upload_to_stratus(app, data, object_key)
        logger.info(f"Uploaded to Stratus: {object_key} -> {result}")

        context.close_with_success()

    except Exception as e:
        logger.error(f"Sync failed: {e}")
        context.close_with_failure()