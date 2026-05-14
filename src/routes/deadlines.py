# routes/deadlines.py
# GET    /deadlines      → all deadlines for logged-in user
# POST   /deadlines      → save confirmed deadlines
# DELETE /deadlines/{id} → remove a deadline

from fastapi import APIRouter, Depends
from src.middleware.auth_guard import get_current_user
from src.models.schemas import SaveDeadlinesRequest, User
from src.services.db_service import db_service

router = APIRouter()


@router.get("/")
async def get_deadlines(user: User = Depends(get_current_user)):
    """Return all saved deadlines for this user."""
    deadlines = db_service.get_deadlines(user.id)
    return {"deadlines": deadlines}


@router.post("/")
async def save_deadlines(
    body: SaveDeadlinesRequest,
    user: User = Depends(get_current_user),
):
    """Save the user-confirmed deadlines to the database."""
    saved = db_service.save_deadlines(user.id, body.deadlines)
    return {"success": True, "saved": saved}


@router.delete("/{deadline_id}")
async def delete_deadline(
    deadline_id: str,
    user: User = Depends(get_current_user),
):
    """Delete a single deadline (only if it belongs to this user)."""
    db_service.delete_deadline(deadline_id, user.id)
    return {"success": True}
