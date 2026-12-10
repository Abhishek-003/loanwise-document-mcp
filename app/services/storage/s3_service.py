
import asyncio

import boto3
from botocore.exceptions import ClientError

from app.config import settings


class S3StorageService:
    """
    Handles document storage operations in AWS S3.
    """

    def __init__(self):
        self.client = boto3.client(
            "s3",
            region_name=settings.AWS_REGION,
        )

        self.bucket_name = settings.S3_BUCKET_NAME

    async def upload_file(
        self,
        file,
        storage_path: str,
    ) -> str:
        """
        Upload a file to S3.

        Returns the S3 object key.
        """

        try:
            await file.seek(0)

            await asyncio.to_thread(
                self.client.upload_fileobj,
                file.file,
                self.bucket_name,
                storage_path,
                ExtraArgs={
                    "ContentType": file.content_type
                    or "application/octet-stream"
                },
            )

            return storage_path

        except ClientError as exc:
            raise RuntimeError(
                f"S3 upload failed: {exc}"
            ) from exc

    async def delete_file(
        self,
        storage_path: str,
    ) -> None:
        """
        Delete a document from S3.
        """

        try:
            await asyncio.to_thread(
                self.client.delete_object,
                Bucket=self.bucket_name,
                Key=storage_path,
            )

        except ClientError as exc:
            raise RuntimeError(
                f"S3 deletion failed: {exc}"
            ) from exc

    async def generate_download_url(
        self,
        storage_path: str,
        expiration: int = 3600,
    ) -> str:
        """
        Generate a temporary download URL.
        """

        try:
            return await asyncio.to_thread(
                self.client.generate_presigned_url,
                "get_object",
                Params={
                    "Bucket": self.bucket_name,
                    "Key": storage_path,
                },
                ExpiresIn=expiration,
            )

        except ClientError as exc:
            raise RuntimeError(
                f"Presigned URL generation failed: {exc}"
            ) from exc

    
    async def download_file(
        self,
        storage_path: str,
    ) -> bytes:
        """
        Download a file from S3 and return its contents as bytes.
        """

        def _download():
            response = self.client.get_object(
                Bucket=self.bucket_name,
                Key=storage_path,
            )

            
            # S3 returns the file content as a streaming body(Stream of binary data).
            # This reads the actual file content into Python as bytes.
            # The result is binary PDF data, not a string
            return response["Body"].read()
        

        try:
            return await asyncio.to_thread(_download)

        except ClientError as exc:
            raise RuntimeError(
                f"S3 download failed: {exc}"
            ) from exc

    
    async def generate_upload_url(
        self,
        storage_path: str,
        content_type: str,
        expiration: int = 3600,
    ) -> str:
        """
        Generate a temporary URL that allows the frontend
        to upload a file directly to S3.
        """

        try:
            return await asyncio.to_thread(
                self.client.generate_presigned_url,
                "put_object",
                Params={
                    "Bucket": self.bucket_name,
                    "Key": storage_path,
                    "ContentType": content_type,
                },
                ExpiresIn=expiration,
            )

        except ClientError as exc:
            raise RuntimeError(
                f"Presigned upload URL generation failed: {exc}"
            ) from exc

    
    async def get_object_metadata(
        self,
        storage_path: str,
    ) -> dict | None:
        """
        Retrieve S3 object metadata without downloading the file.

        Returns None if the object does not exist.
        """

        def _head_object():
            return self.client.head_object(
                Bucket=self.bucket_name,
                Key=storage_path,
            )

        try:
            return await asyncio.to_thread(_head_object)

        except ClientError as exc:
            error_code = exc.response.get(
                "Error", {}
            ).get("Code")

            if error_code in ("404", "NoSuchKey", "NotFound"):
                return None

            raise RuntimeError(
                f"Could not verify S3 object: {exc}"
            ) from exc





s3_storage = S3StorageService()
