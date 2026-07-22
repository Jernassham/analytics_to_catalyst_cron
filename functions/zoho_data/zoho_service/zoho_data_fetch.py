import json
import time
import logging
import requests

from config.settings import WORKSPACE_ID, VIEW_ID, ORG_ID
from database.mongodb import get_access_token

logger = logging.getLogger()

BASE_URL = "https://analyticsapi.zoho.in/restapi/v2"  # matches your .in data center

def _create_export_job(headers):
    """Step 1: Kick off an async export job for the view."""
    url = f"{BASE_URL}/bulk/workspaces/{WORKSPACE_ID}/views/{VIEW_ID}/data"
    config = {"responseFormat": "json"}
    params = {"CONFIG": json.dumps(config)}
    response = requests.get(url, headers=headers, params=params)
    logger.info(f"Create job status: {response.status_code}")
    if response.status_code != 200:
        logger.error(response.text)
        response.raise_for_status()
    result = response.json()
    job_id = result["data"]["jobId"]
    logger.info(f"Export job created: {job_id}")
    return job_id

def _poll_job_status(job_id, headers, interval=10, timeout=300):
    """Step 2: Poll job status until it's complete (JOBCODE 1004) or fails."""
    url = f"{BASE_URL}/bulk/workspaces/{WORKSPACE_ID}/exportjobs/{job_id}"
    waited = 0
    while waited < timeout:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()["data"]
        job_code = data.get("jobCode")
        job_status = data.get("jobStatus")
        logger.info(f"Job status: {job_status} (code {job_code})")
        if job_code == "1004":  # JOB COMPLETED
            return data
        if job_code not in ("1001", "1002"):  # not queued/in-progress
            raise Exception(f"Export job failed: {data}")
        time.sleep(interval)
        waited += interval
    raise Exception("Timed out waiting for export job to complete")

def _download_export(job_id, headers):
    """Step 3: Download the completed export data."""
    url = f"{BASE_URL}/bulk/workspaces/{WORKSPACE_ID}/exportjobs/{job_id}/data"
    response = requests.get(url, headers=headers)
    logger.info(f"Download status: {response.status_code}")
    if response.status_code != 200:
        logger.error(response.text)
        response.raise_for_status()
    return response.json()

def fetch_zoho_data():
    access_token = get_access_token()
    if not access_token:
        raise Exception("Access token not found")
    headers = {
        "Authorization": f"Zoho-oauthtoken {access_token}",
        "ZANALYTICS-ORGID": ORG_ID,
    }
    job_id = _create_export_job(headers)
    _poll_job_status(job_id, headers)
    return _download_export(job_id, headers)