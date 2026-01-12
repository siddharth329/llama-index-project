import os
import logging
from pathlib import Path

from app.configs.s3_config import s3_client
from app.exception.exception import AppException
from app.models.s3_object import S3Object

def download_file_to_local_path(s3_object: S3Object, local_path: Path) -> None:
    os.makedirs(os.path.dirname(local_path), exist_ok=True) # To make sure that path directory exist kare

    try:
        s3_client.download_file(s3_object.bucket_name, s3_object.key, local_path)
        logging.info(f"Downloaded {s3_object.bucket_name}/{s3_object.key} to {local_path}")

    except Exception as e:
        logging.error(e)
        raise AppException(f"Download failed for {s3_object.bucket_name}/{s3_object.key}")
