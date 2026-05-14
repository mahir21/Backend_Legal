# auth_guard.py
# FastAPI dependency — inject this into any route that requires login.
# Usage:  async def my_route(user=Depends(get_current_user)):
#
# For MVP: accepts any Bearer token and returns a mock user.
# TODO: Replace mock with real Azure AD B2C JWT validation.

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from src.models.schemas import User

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> User:
    token = credentials.credentials

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No token provided. Please log in.",
        )

    # ── TODO: Real JWT validation ──────────────────────────────────────
    # from jose import jwt
    # payload = jwt.decode(token, settings.azure_client_secret, algorithms=["RS256"])
    # return User(id=payload["sub"], email=payload["email"])
    # ──────────────────────────────────────────────────────────────────

    # MVP mock user — replace this once Azure AD is wired up
    return User(id="mock-user-id", email="user@lawfirm.com", firm_name="Demo Law Firm")
