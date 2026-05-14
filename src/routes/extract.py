# routes/extract.py
# POST /extract
# Receives a PDF upload, runs AI extraction, returns structured deadlines.

from fastapi import APIRouter, UploadFile, File, Depends
from src.middleware.auth_guard import get_current_user
from src.models.schemas import ExtractResponse, User
from src.services.pdf_service import pdf_service
from src.services.ai_service import ai_service
from src.services.db_service import db_service

router = APIRouter()


@router.post("/", response_model=ExtractResponse)
async def extract_deadlines(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),   # requires login
):
    """
    Upload a court order PDF.
    Returns a list of extracted deadlines ready for user review.
    """
    # Step 1: Read the uploaded file into bytes
    file_bytes = await file.read()

    # Step 2: Extract raw text from the PDF
    pdf_text = pdf_service.extract_text(file_bytes)

    # Step 3: Send text to AI — get deadlines back
    deadlines = ai_service.extract_deadlines(pdf_text)

    # Step 4: Record the upload in the database
    db_service.save_upload(user_id=user.id, file_name=file.filename)

    return ExtractResponse(
        success=True,
        file_name=file.filename,
        deadlines=deadlines,
    )
