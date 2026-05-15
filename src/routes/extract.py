# routes/extract.py
# POST /extract
# Receives a PDF upload, stores it in Azure Blob Storage,
# extracts text via Azure Document Intelligence, parses structured hearings.

from fastapi import APIRouter, UploadFile, File, Depends
from src.middleware.auth_guard import get_current_user
from src.models.schemas import ExtractResponse, User
from src.services.blob_service import blob_service
from src.services.pdf_service import pdf_service
from src.services.parser_service import parser_service
# from src.services.db_service import db_service  # TODO: uncomment when DB is ready

router = APIRouter()


@router.post("/", response_model=ExtractResponse)
async def extract_text(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
):
    """
    Upload a court order PDF.
    Stores the file in Azure Blob Storage, extracts text via Azure Document
    Intelligence, and returns structured court hearing entries.
    """
    file_bytes = await file.read()

    # Upload original PDF to Azure Blob Storage
    blob_url = blob_service.upload_pdf(
        file_bytes=file_bytes,
        file_name=file.filename,
        user_id=user.id,
    )

    # Extract raw text via Azure Document Intelligence
    extracted_text = pdf_service.extract_text(file_bytes)

    # Parse structured hearings from the raw text
    hearings = parser_service.extract_hearings(extracted_text)

    # TODO: Record the upload in the database for audit logging
    # db_service.save_upload(user_id=user.id, file_name=file.filename, blob_url=blob_url)

    return ExtractResponse(
        success=True,
        file_name=file.filename,
        blob_url=blob_url,
        hearings=hearings,
    )
