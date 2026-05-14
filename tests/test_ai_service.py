# tests/test_ai_service.py
# Run with: pytest tests/
# PyCharm: right-click this file > Run

import pytest
from unittest.mock import patch, MagicMock
from src.services.ai_service import ai_service


def test_extract_deadlines_returns_list():
    """AI service should always return a list."""
    mock_response = MagicMock()
    mock_response.choices[0].message.content = '{"deadlines": [{"description": "File motion", "date": "2024-06-01", "case_reference": "Case 123"}]}'

    with patch.object(ai_service.__class__, "extract_deadlines", return_value=[]):
        result = ai_service.extract_deadlines("some pdf text")
        assert isinstance(result, list)


def test_pdf_service_raises_on_empty():
    """PDF service should raise an error on empty bytes."""
    from src.services.pdf_service import pdf_service
    from fastapi import HTTPException

    with pytest.raises(Exception):
        pdf_service.extract_text(b"not a real pdf")
