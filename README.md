# Zoho Analytics → Catalyst Stratus sync

A Zoho Catalyst **Job function** (Python 3.10) that exports two views from Zoho Analytics and
stores each one as a dated JSON file in a Catalyst Stratus bucket. It is meant to run once a day
from a Catalyst Job Scheduling cron.

| Dataset | Zoho Analytics view (env var) | Stratus object |
|---|---|---|
| Due aging | `VIEW_ID` | `due_aging/due_aging_YYYY-MM-DD.json` |
| Aquapartner mapping | `vid` | `aquapartner_mapping/aquapartner_mapping_YYYY-MM-DD.json` |

Running it again on the same day overwrites that day's files, so reruns never duplicate data.

## How it works

1. Read the Zoho OAuth access token from MongoDB (`database/mongodb.py`).
2. For each view, call the Zoho Analytics bulk export API (`analyticsapi.zoho.in`, India data
   center): create an export job, poll until it completes, download the JSON
   (`zoho_service/`).
3. Upload each result to Stratus (`stratus/uploader.py`).
4. Report success or failure to Catalyst (`context.close_with_success()` / `close_with_failure()`).

## Project structure

```
catalyst.json                       Catalyst project config (functions source and targets)
functions/zoho_data/
  main.py                           Job handler: handler(job_request, context)
  catalyst-config.json              Function config: type "job", stack python_3_10
  requirements.txt                  Python dependencies
  config/settings.py                Reads environment variables
  database/mongodb.py               Fetches the Zoho access token from MongoDB
  zoho_service/zoho_data_fetch.py   Export of the due aging view (VIEW_ID)
  zoho_service/zoho_data_fetch1.py  Export of the Aqmap view (vid)
  stratus/uploader.py               Uploads JSON to the Stratus bucket
  local_test.py                     Runs the Zoho fetch locally, without Catalyst
  .env.example                      Template for the required environment variables
```

## Environment variables

Copy `functions/zoho_data/.env.example` to `functions/zoho_data/.env` and fill in the values.
`.env` is git-ignored and must never be committed. In the Catalyst console, set the same
variables on the function.

| Variable | Purpose |
|---|---|
| `MONGO_URI` | MongoDB connection string |
| `DATABASE_NAME` | Database that holds the access token |
| `COLLECTION_NAME` | Collection that holds the access token (field `access_token`) |
| `WORKSPACE_ID` | Zoho Analytics workspace ID |
| `ORG_ID` | Zoho Analytics organization ID |
| `VIEW_ID` | View ID of the due aging view |
| `vid` | View ID of the Aquapartner mapping (Aqmap) view |
| `STRATUS_BUCKET_NAME` | Stratus bucket to upload to (must exist in the active project) |

## Setup

Prerequisites: Python 3.10, Node.js, and the Catalyst CLI (`npm install -g zcatalyst-cli`).

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r functions\zoho_data\requirements.txt
copy functions\zoho_data\.env.example functions\zoho_data\.env   # then fill in values
catalyst login
catalyst project:use <project_id>      # see: catalyst project:list
```

## Running locally

**Fetch only** (Zoho + MongoDB, no Catalyst, no upload). This saves the exports as local JSON
files:

```powershell
cd functions\zoho_data
python local_test.py
```

**Full job** (fetch + upload to Stratus in the active project's Development environment, without
deploying):

```powershell
'{"job_details":{"job_meta_details":{"params":{}}}}' | Out-File -Encoding ascii job_input.json
catalyst functions:execute zoho_data --input job_input.json
```

Success ends with `Job finished successfully` and `[status - zoho_data] SUCCESS`.

## Deploying and scheduling

```powershell
catalyst deploy --only functions:zoho_data
```

Then, in the Catalyst console (Development):

1. **Stratus:** create the bucket named in `STRATUS_BUCKET_NAME`.
2. **Functions › zoho_data:** add the environment variables listed above.
3. **Job Scheduling › Job Pool:** type *Function*, 512 MB. The pool's memory must be higher than
   the function's memory, and the type cannot be changed later.
4. **Job:** target function `zoho_data`.
5. **Cron:** Pre-defined, `0 2 * * *`, timezone `Asia/Kolkata` (02:00 IST daily). Only
   Pre-defined crons carry over to Production.
6. Submit an instant job and check the logs for `Job finished successfully`.

Job functions have a 15-minute execution limit. Each export waits up to 5 minutes.

## Troubleshooting

| Error | Cause and fix |
|---|---|
| `Error getting latest runtime version` | The Catalyst CLI could not reach pypi.org (often caused by endpoint security software resetting the connection). Rerun the command, or retry it in a loop. |
| `Access token not found` | No token document in MongoDB. Check `MONGO_URI`, `DATABASE_NAME`, `COLLECTION_NAME`. |
| Stratus / bucket error | The bucket in `STRATUS_BUCKET_NAME` does not exist in the active project. |
| `Unable to read input source` | Run `functions:execute` from the folder that contains `job_input.json`. |

actually in env file i need MONGO_URI = "/"
DATABASE_NAME = ""
COLLECTION_NAME="AccessToken"

WORKSPACE_ID=""
VIEW_ID=""
ORG_ID=""

STRATUS_BUCKET_NAME=""


vid=""


