"""S3 storage configuration from environment variables."""
from __future__ import annotations

import os


class S3Config:
    bucket: str = os.getenv("S3_BUCKET_NAME", "nomina-dev-storage")
    region: str = os.getenv("S3_REGION", "us-east-1")
    endpoint_url: str | None = os.getenv("S3_ENDPOINT_URL")  # MinIO: http://minio:9000
    presigned_url_expiration: int = int(
        os.getenv("S3_PRESIGNED_URL_EXPIRATION", "3600")
    )
