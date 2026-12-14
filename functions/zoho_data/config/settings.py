from dotenv import load_dotenv
import os

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME")
COLLECTION_NAME = os.getenv("COLLECTION_NAME")


WORKSPACE_ID=os.getenv("WORKSPACE_ID")
VIEW_ID=os.getenv("VIEW_ID")
ORG_ID=os.getenv("ORG_ID")
STRATUS_BUCKET_NAME = os.getenv("STRATUS_BUCKET_NAME") 
# View ID for the Aquapartner mapping (Aqmap) export, used by zoho_data_fetch1.py
vid = os.getenv("vid")
