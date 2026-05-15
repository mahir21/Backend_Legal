"""
Quick smoke-test: Azure Document Intelligence + Azure Blob Storage.
Run with:  .venv/bin/python test_azure_pipeline.py

Does NOT touch the database or Azure OpenAI.
"""

import sys

# ── 1. Load settings ──────────────────────────────────────────────────
from src.config import settings

print("=== Azure Pipeline Smoke Test ===\n")
print(f"Document Intelligence endpoint : {settings.azure_document_intelligence_endpoint}")
print(f"Blob Storage account           : {settings.azure_storage_container_name}")
print()

# ── 2. Read a real PDF (or use a tiny embedded one) ───────────────────
import os

PDF_PATH = None
for f in os.listdir("."):
    if f.lower().endswith(".pdf"):
        PDF_PATH = f
        break

if PDF_PATH:
    print(f"Found PDF to test with: {PDF_PATH}")
    with open(PDF_PATH, "rb") as fh:
        file_bytes = fh.read()
    file_name = PDF_PATH
else:
    # Minimal valid 1-page PDF with the text "Test court order deadline: 2025-01-01"
    print("No PDF found in project root — using embedded minimal PDF.")
    file_bytes = (
        b"%PDF-1.4\n"
        b"1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
        b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
        b"3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Parent 2 0 R"
        b"/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>endobj\n"
        b"4 0 obj<</Length 60>>stream\n"
        b"BT /F1 12 Tf 100 700 Td (Test court order deadline: 2025-01-01) Tj ET\n"
        b"endstream\nendobj\n"
        b"5 0 obj<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>endobj\n"
        b"xref\n0 6\n0000000000 65535 f \n"
        b"trailer<</Size 6/Root 1 0 R>>\nstartxref\n0\n%%EOF"
    )
    file_name = "test_court_order.pdf"

print(f"File size: {len(file_bytes):,} bytes\n")

# ── 3. Test Azure Document Intelligence ───────────────────────────────
print("--- Step 1: Azure Document Intelligence ---")
try:
    from azure.ai.documentintelligence import DocumentIntelligenceClient
    from azure.core.credentials import AzureKeyCredential

    doc_client = DocumentIntelligenceClient(
        endpoint=settings.azure_document_intelligence_endpoint,
        credential=AzureKeyCredential(settings.azure_document_intelligence_key),
    )

    poller = doc_client.begin_analyze_document(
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

    extracted_text = "\n\n".join(pages_text)

    if extracted_text:
        print(f"SUCCESS — extracted {len(extracted_text)} characters")
        print(f"Preview: {extracted_text[:200]!r}")
    else:
        print("WARNING — Document Intelligence returned no text (image-only PDF?)")

except Exception as e:
    print(f"FAILED — {e}")
    sys.exit(1)

print()

# ── 4. Test Azure Blob Storage ────────────────────────────────────────
print("--- Step 2: Azure Blob Storage ---")
try:
    import uuid
    from azure.storage.blob import BlobServiceClient

    blob_client_svc = BlobServiceClient.from_connection_string(
        settings.azure_storage_connection_string
    )

    blob_name = f"test-user/{uuid.uuid4()}/{file_name}"
    blob_client = blob_client_svc.get_blob_client(
        container=settings.azure_storage_container_name,
        blob=blob_name,
    )
    blob_client.upload_blob(file_bytes, overwrite=True)
    blob_url = blob_client.url

    print(f"SUCCESS — file uploaded to blob storage")
    print(f"Blob URL: {blob_url}")

except Exception as e:
    print(f"FAILED — {e}")
    sys.exit(1)

print()
print("=== All Azure services reachable. Pipeline is ready. ===")
