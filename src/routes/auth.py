# routes/auth.py
# Auth endpoints — placeholder for Azure AD B2C integration.

from fastapi import APIRouter
from src.models.schemas import User

router = APIRouter()


@router.get("/me", response_model=User)
async def get_me():
    """
    Returns the currently logged-in user.
    MVP: returns mock user.
    TODO: Validate Azure AD token and return real user from DB.
    """
    return User(id="mock-user-id", email="user@lawfirm.com", firm_name="Demo Law Firm")

# TODO: Add Azure AD B2C OAuth callback
# @router.post("/azure/callback")
# async def azure_callback(code: str):
#     ...
