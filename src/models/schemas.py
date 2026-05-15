# schemas.py
# Pydantic models define the shape of data going IN and OUT of your API.
# FastAPI uses these automatically for validation and documentation.

from pydantic import BaseModel
from typing import Optional
from datetime import date


class Deadline(BaseModel):
    id: Optional[str] = None
    description: str
    date: str                    # YYYY-MM-DD format
    case_reference: str = ""
    synced_to_calendar: bool = False


class CourtHearing(BaseModel):
    event: str
    date: str
    time: str
    location: str


class ExtractResponse(BaseModel):
    success: bool
    file_name: str
    blob_url: str
    hearings: list[CourtHearing]


class SaveDeadlinesRequest(BaseModel):
    deadlines: list[Deadline]


class CalendarSyncRequest(BaseModel):
    deadlines: list[Deadline]
    provider: str                # "google" or "microsoft"


class CalendarSyncResponse(BaseModel):
    success: bool
    synced: int


class User(BaseModel):
    id: str
    email: str
    firm_name: str = ""


class HealthResponse(BaseModel):
    status: str
    version: str = "1.0.0"
