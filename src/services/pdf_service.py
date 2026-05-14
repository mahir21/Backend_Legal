# pdf_service.py
# Reads a PDF file (as bytes) and returns the raw text inside it.
# pdfplumber is better than pypdf for complex court order layouts.

import pdfplumber
import io
from fastapi import HTTPException


class PDFService:
    @staticmethod
    def extract_text(file_bytes: bytes) -> str:
        """
        Takes raw PDF bytes, returns all text as a single string.
        Raises HTTPException if the file is not a valid PDF.
        """
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                pages = []
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        pages.append(text)

                if not pages:
                    raise HTTPException(
                        status_code=400,
                        detail="PDF appears to be empty or image-only. "
                               "Please upload a text-based PDF.",
                    )

                return "\n\n".join(pages)

        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to read PDF: {str(e)}",
            )


pdf_service = PDFService()
