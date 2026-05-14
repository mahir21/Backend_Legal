# routes/calendar.py
# POST /calendar/sync → push deadlines to Google or Outlook

from fastapi import APIRouter, Depends
from src.middleware.auth_guard import get_current_user
from src.models.schemas import CalendarSyncRequest, CalendarSyncResponse, User
from src.services.calendar_service import calendar_service

router = APIRouter()


@router.post("/sync", response_model=CalendarSyncResponse)
async def sync_to_calendar(
    body: CalendarSyncRequest,
    user: User = Depends(get_current_user),
):
    """Push a list of confirmed deadlines to the user's calendar."""
    count = await calendar_service.sync_deadlines(
        deadlines=body.deadlines,
        provider=body.provider,
        user=user,
    )
    return CalendarSyncResponse(success=True, synced=count)
