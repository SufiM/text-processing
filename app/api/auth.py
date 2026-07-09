import logging
from fastapi import APIRouter
from app.core.security import authenticate_user, create_access_token
from app.schemas.auth import LoginRequest, TokenResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest) -> TokenResponse:
    authenticate_user(payload.username, payload.password)
    token = create_access_token(subject=payload.username)
    logger.info("User '%s' logged in", payload.username)
    return TokenResponse(access_token=token)
