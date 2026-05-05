"""S3 storage implementation using boto3."""
from __future__ import annotations

import mimetypes
from uuid import uuid4

import boto3
from botocore.exceptions import ClientError

from ..config import S3Config
from ..domain.storage_service import StorageFile


# Allowed MIME → magic-bytes prefix mapping for basic content-type validation.
_MAGIC_BYTES: dict[str, bytes] = {
    "application/pdf": b"%PDF",
    "image/jpeg": b"\xff\xd8\xff",
    "image/png": b"\x89PNG",
}


class FileValidationError(Exception):
    """Raised when uploaded file fails validation."""


class S3StorageService:
    """Concrete S3 storage with tenant isolation."""

    def __init__(
        self,
        bucket: str | None = None,
        region: str | None = None,
        s3_client=None,
    ):
        self._bucket = bucket or S3Config.bucket
        self._region = region or S3Config.region
        if s3_client:
            self._s3 = s3_client
        else:
            import os
            endpoint_url = os.getenv("S3_ENDPOINT_URL")
            kwargs = {"region_name": self._region}
            if endpoint_url:
                kwargs["endpoint_url"] = endpoint_url
                kwargs["aws_access_key_id"] = os.getenv("AWS_ACCESS_KEY_ID", "minioadmin")
                kwargs["aws_secret_access_key"] = os.getenv("AWS_SECRET_ACCESS_KEY", "minioadmin")
            self._s3 = boto3.client("s3", **kwargs)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def validate_file(
        self,
        content: bytes,
        content_type: str,
        allowed_types: list[str],
        max_size_mb: int,
    ) -> None:
        if content_type not in allowed_types:
            raise FileValidationError(
                f"Tipo de archivo no permitido: {content_type}. "
                f"Permitidos: {', '.join(allowed_types)}"
            )
        max_bytes = max_size_mb * 1024 * 1024
        if len(content) > max_bytes:
            raise FileValidationError(
                f"Archivo excede el tamaño máximo ({max_size_mb}MB). "
                f"Tamaño: {len(content) / (1024*1024):.1f}MB"
            )
        expected_magic = _MAGIC_BYTES.get(content_type)
        if expected_magic and not content[:len(expected_magic)].startswith(expected_magic):
            raise FileValidationError(
                f"El contenido del archivo no coincide con el tipo declarado ({content_type})."
            )

    async def upload(
        self,
        prefix: str,
        tenant_id: str,
        filename: str,
        content: bytes,
        content_type: str,
        *,
        max_size_mb: int = 10,
    ) -> StorageFile:
        ext = _ext_from_content_type(content_type)
        key = f"{tenant_id}/{prefix}/{uuid4()}.{ext}"
        return await self.upload_with_key(key, content, content_type)

    async def upload_with_key(
        self,
        key: str,
        content: bytes,
        content_type: str,
    ) -> StorageFile:
        self._s3.put_object(
            Bucket=self._bucket,
            Key=key,
            Body=content,
            ContentType=content_type,
            ServerSideEncryption="AES256",
        )
        return StorageFile(key=key, content_type=content_type, size_bytes=len(content))

    async def generate_presigned_url(
        self,
        key: str,
        expiration_seconds: int = 3600,
    ) -> str:
        return self._s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": self._bucket, "Key": key},
            ExpiresIn=expiration_seconds,
        )

    async def delete(self, key: str) -> None:
        try:
            self._s3.delete_object(Bucket=self._bucket, Key=key)
        except ClientError:
            pass  # idempotent delete


def _ext_from_content_type(ct: str) -> str:
    ext = mimetypes.guess_extension(ct, strict=False) or ""
    return ext.lstrip(".")
