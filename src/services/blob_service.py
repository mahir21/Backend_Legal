# blob_service.py
# Uploads PDF files to Azure Blob Storage.
# Files are stored under: <container>/<user_id>/<uuid>/<filename>

import uuid
from azure.storage.blob import BlobServiceClient
from fastapi import HTTPException
from src.config import settings


class BlobService:
    def __init__(self):
        self._client = None

    @property
    def client(self) -> BlobServiceClient:
        if self._client is None:
            self._client = BlobServiceClient.from_connection_string(
                settings.azure_storage_connection_string
            )
        return self._client

    def upload_pdf(self, file_bytes: bytes, file_name: str, user_id: str) -> str:
        """
        Uploads a PDF to Azure Blob Storage.
        Returns the public blob URL.
        """
        try:
            blob_name = f"{user_id}/{uuid.uuid4()}/{file_name}"
            blob_client = self.client.get_blob_client(
                container=settings.azure_storage_container_name,
                blob=blob_name,
            )
            blob_client.upload_blob(file_bytes, overwrite=True)
            return blob_client.url
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to upload file to Azure Blob Storage: {str(e)}",
            )


blob_service = BlobService()
