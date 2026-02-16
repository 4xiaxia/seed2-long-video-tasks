"""Storage service for S3/MinIO operations."""

import logging
from datetime import datetime, timedelta
from typing import BinaryIO
import boto3
from botocore.client import Config
from botocore.exceptions import ClientError

from app.config import settings
from app.core.exceptions import AppException

logger = logging.getLogger(__name__)


class StorageService:
    """Service for S3/MinIO storage operations."""

    def __init__(self) -> None:
        """Initialize S3 client."""
        self.s3_client = boto3.client(
            "s3",
            endpoint_url=settings.s3_endpoint_url,
            aws_access_key_id=settings.s3_access_key,
            aws_secret_access_key=settings.s3_secret_key,
            config=Config(signature_version="s3v4"),
            region_name=settings.s3_region,
            use_ssl=settings.s3_use_ssl,
        )
        self.bucket_name = settings.s3_bucket_name

    def ensure_bucket_exists(self) -> None:
        """Ensure the S3 bucket exists, create if it doesn't."""
        try:
            self.s3_client.head_bucket(Bucket=self.bucket_name)
            logger.info(f"Bucket {self.bucket_name} exists")
        except ClientError as e:
            error_code = e.response.get("Error", {}).get("Code")
            if error_code == "404":
                logger.info(f"Creating bucket {self.bucket_name}")
                try:
                    self.s3_client.create_bucket(Bucket=self.bucket_name)
                except ClientError as create_error:
                    logger.error(f"Failed to create bucket: {create_error}")
                    raise AppException(f"Failed to create bucket: {create_error}")
            else:
                logger.error(f"Error checking bucket: {e}")
                raise AppException(f"Error checking bucket: {e}")

    def generate_presigned_upload_url(
        self, key: str, expires_in: int = 3600
    ) -> tuple[str, datetime]:
        """
        Generate a presigned URL for uploading a file.

        Args:
            key: S3 object key
            expires_in: URL expiration time in seconds

        Returns:
            Tuple of (presigned URL, expiration datetime)
        """
        try:
            url = self.s3_client.generate_presigned_url(
                "put_object",
                Params={"Bucket": self.bucket_name, "Key": key},
                ExpiresIn=expires_in,
            )
            expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
            return url, expires_at
        except ClientError as e:
            logger.error(f"Failed to generate presigned upload URL: {e}")
            raise AppException(f"Failed to generate upload URL: {e}")

    def generate_presigned_download_url(
        self, key: str, expires_in: int = 3600
    ) -> tuple[str, datetime]:
        """
        Generate a presigned URL for downloading a file.

        Args:
            key: S3 object key
            expires_in: URL expiration time in seconds

        Returns:
            Tuple of (presigned URL, expiration datetime)
        """
        try:
            url = self.s3_client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket_name, "Key": key},
                ExpiresIn=expires_in,
            )
            expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
            return url, expires_at
        except ClientError as e:
            logger.error(f"Failed to generate presigned download URL: {e}")
            raise AppException(f"Failed to generate download URL: {e}")

    def upload_file(self, file: BinaryIO, key: str, content_type: str | None = None) -> str:
        """
        Upload a file to S3.

        Args:
            file: File object
            key: S3 object key
            content_type: MIME type

        Returns:
            S3 object key
        """
        try:
            extra_args = {}
            if content_type:
                extra_args["ContentType"] = content_type

            self.s3_client.upload_fileobj(file, self.bucket_name, key, ExtraArgs=extra_args)
            logger.info(f"Uploaded file to {key}")
            return key
        except ClientError as e:
            logger.error(f"Failed to upload file: {e}")
            raise AppException(f"Failed to upload file: {e}")

    def download_file(self, key: str, file_path: str) -> None:
        """
        Download a file from S3.

        Args:
            key: S3 object key
            file_path: Local file path to save
        """
        try:
            self.s3_client.download_file(self.bucket_name, key, file_path)
            logger.info(f"Downloaded file from {key} to {file_path}")
        except ClientError as e:
            logger.error(f"Failed to download file: {e}")
            raise AppException(f"Failed to download file: {e}")

    def delete_file(self, key: str) -> None:
        """
        Delete a file from S3.

        Args:
            key: S3 object key
        """
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=key)
            logger.info(f"Deleted file {key}")
        except ClientError as e:
            logger.error(f"Failed to delete file: {e}")
            raise AppException(f"Failed to delete file: {e}")

    def file_exists(self, key: str) -> bool:
        """
        Check if a file exists in S3.

        Args:
            key: S3 object key

        Returns:
            True if file exists, False otherwise
        """
        try:
            self.s3_client.head_object(Bucket=self.bucket_name, Key=key)
            return True
        except ClientError:
            return False

    def get_file_size(self, key: str) -> int:
        """
        Get file size in bytes.

        Args:
            key: S3 object key

        Returns:
            File size in bytes
        """
        try:
            response = self.s3_client.head_object(Bucket=self.bucket_name, Key=key)
            return response["ContentLength"]
        except ClientError as e:
            logger.error(f"Failed to get file size: {e}")
            raise AppException(f"Failed to get file size: {e}")
