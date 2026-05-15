# pdf_service.py
# Sends PDF bytes to Azure Document Intelligence (prebuilt-read model)
# and returns all extracted text as a single string.

from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential
from fastapi import HTTPException
from src.config import settings


class PDFService:
    def __init__(self):
        self._client = None

    @property
    def client(self) -> DocumentIntelligenceClient:
        if self._client is None:
            self._client = DocumentIntelligenceClient(
                endpoint=settings.azure_document_intelligence_endpoint,
                credential=AzureKeyCredential(settings.azure_document_intelligence_key),
            )
        return self._client

    def extract_text(self, file_bytes: bytes) -> str:
        """
        Sends raw PDF bytes to Azure Document Intelligence.
        Returns all page text joined as a single string.
        Raises HTTPException on failure or empty document.
        """
        try:
            poller = self.client.begin_analyze_document(
                model_id="prebuilt-read",
                body=file_bytes,
                content_type="application/octet-stream",
            )
            result = poller.result()

            pages_text = []
            for page in result.pages or []:
                lines = [line.content for line in (page.lines or [])]
                if lines:
                    pages_text.append("\n".join(lines))

            if not pages_text:
                raise HTTPException(
                    status_code=400,
                    detail="Document appears to be empty or unreadable by Azure Document Intelligence.",
                )

            return "\n\n".join(pages_text)

        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Azure Document Intelligence failed: {str(e)}",
            )


pdf_service = PDFService()
