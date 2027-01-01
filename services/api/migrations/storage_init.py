"""Create the private bucket before starting the API."""

import os
import time
from contextlib import closing

from botocore.exceptions import ClientError, EndpointConnectionError

from app.infrastructure.storage.s3 import configured_client

if __name__ == "__main__":
    bucket = os.environ["STORAGE_BUCKET"]
    with closing(configured_client()) as client:
        for attempt in range(20):
            try:
                client.head_bucket(Bucket=bucket)
                break
            except EndpointConnectionError:
                if attempt == 19:
                    raise
                time.sleep(1)
            except ClientError as error:
                if error.response["ResponseMetadata"]["HTTPStatusCode"] != 404:
                    raise
                client.create_bucket(Bucket=bucket)
                client.head_bucket(Bucket=bucket)
                break
