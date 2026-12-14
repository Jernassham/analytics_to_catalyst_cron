"""Run the Zoho Analytics fetch locally, without Catalyst triggers or Stratus.

Usage (from functions/zoho_data):  python local_test.py
Credentials are read from .env (see .env.example).
"""
import json
import logging
import sys
import time

from dotenv import load_dotenv

load_dotenv()  # load .env before config.settings reads os.environ

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

from main import fetch_all, _row_count  # noqa: E402


def run():
    start = time.monotonic()
    try:
        for object_key, data in fetch_all():
            out_file = object_key.replace("/", "__")
            with open(out_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            print(f"OK  {object_key}: {_row_count(data)} rows -> saved to {out_file}")
    except Exception as e:
        logging.exception(f"Local test failed: {e}")
        sys.exit(1)
    print(f"Done in {time.monotonic() - start:.1f}s (Stratus upload skipped locally)")


if __name__ == "__main__":
    run()
