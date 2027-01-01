import os
from contextlib import closing

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError


def s3_client(endpoint, access_key, secret_key):
    return boto3.session.Session().client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name="us-east-1",
        config=Config(
            signature_version="s3v4",
            s3={"addressing_style": "path"},
            connect_timeout=2,
            read_timeout=3,
            retries={"total_max_attempts": 1},
        ),
    )


def configured_client(prefix="S3"):
    return s3_client(
        *(os.environ[f"{prefix}_{field}"] for field in ("ENDPOINT", "ACCESS_KEY", "SECRET_KEY"))
    )


class S3Storage:
    def __init__(self, client, bucket):
        self.client = client
        self.bucket = bucket

    def close(self):
        self.client.close()

    def read(self, key: str, size: int) -> bytes:
        try:
            response = self.client.get_object(Bucket=self.bucket, Key=key)
            with closing(response["Body"]) as stream:
                if response["ContentLength"] != size:
                    raise OSError("Unexpected original size")
                return stream.read()
        except (BotoCoreError, ClientError) as exc:
            raise OSError("Original storage unavailable") from exc

    def create(self, key: str, raw: bytes, media: str):
        try:
            self.client.put_object(
                Bucket=self.bucket, Key=key, Body=raw, ContentType=media, IfNoneMatch="*"
            )
        except (BotoCoreError, ClientError) as exc:
            raise OSError("Original storage unavailable") from exc
