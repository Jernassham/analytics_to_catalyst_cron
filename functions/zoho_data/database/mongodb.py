import logging
from pymongo import MongoClient
from config.settings import MONGO_URI, DATABASE_NAME, COLLECTION_NAME

logger = logging.getLogger()
_client = None

def get_database():
    global _client
    try:
        if _client is None:
            _client = MongoClient(MONGO_URI)
            logger.info("MongoDB Connected Successfully")
        database = _client[DATABASE_NAME]
        logger.info(f"Database Selected: {DATABASE_NAME}")
        return database
    except Exception as e:
        logger.error(f"MongoDB Connection Failed: {e}")
        return None

def get_access_token():
    database = get_database()
    if database is None:
        return None
    collection = database[COLLECTION_NAME]
    logger.info(f"Collection Selected: {COLLECTION_NAME}")
    document = collection.find_one()
    if document:
        logger.info("Access Token Fetched Successfully")
        return document["access_token"]
    logger.error("Access Token Not Found")
    return None