import os

import boto3

s3_client = boto3.client(
    "s3",
    aws_access_key_id=os.environ.get("AWS_S3_ACCESS_KEY"),
    aws_secret_access_key=os.environ.get("AWS_S3_SECRET_KEY"),
    endpoint_url=os.environ.get("AWS_S3_ENDPOINT"),)