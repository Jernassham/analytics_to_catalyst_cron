import json
import zcatalyst_sdk
from config.settings import STRATUS_BUCKET_NAME

def upload_to_stratus(app, data, object_key):
    stratus = app.stratus()
    bucket = stratus.bucket(STRATUS_BUCKET_NAME)
    res = bucket.put_object(
        object_key,
        json.dumps(data),
        {'overwrite': 'true', 'content_type': 'application/json'}
    )
    return res