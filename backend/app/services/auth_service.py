from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, Header, HTTPException

from app.config import request_settings
from app.services.user_service import get_user_by_id

JWT_ALGORITHM = "HS256"
ISSUER = "veropay"
ONBOARDING_SECONDS = 300


def password_hash(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("ascii")


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("ascii"))
    except (ValueError, UnicodeError):
        return False


def _unauthorized():
    return HTTPException(401, "Invalid or expired authorization.",
                         headers={"WWW-Authenticate": "Bearer"})


def _sign(subject: str, purpose: str, lifetime: timedelta) -> str:
    issued = datetime.now(timezone.utc)
    return jwt.encode(
        {"sub": subject, "iss": ISSUER, "aud": purpose, "iat": issued, "exp": issued + lifetime},
        request_settings.get().jwt_secret,
        algorithm=JWT_ALGORITHM,
    )


def create_access_token(user_id: int) -> str:
    return _sign(str(user_id), "access", timedelta(minutes=request_settings.get().token_minutes))


def create_onboarding_token() -> str:
    return _sign("vehicle-prefill", "onboarding", timedelta(seconds=ONBOARDING_SECONDS))


def _bearer(authorization: str | None = Header(default=None)) -> str:
    parts = (authorization or "").split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise _unauthorized()
    return parts[1]


def _decode(token: str, purpose: str) -> str:
    try:
        claims = jwt.decode(
            token, request_settings.get().jwt_secret, algorithms=[JWT_ALGORITHM],
            issuer=ISSUER, audience=purpose,
            options={"require": ["sub", "iss", "aud", "iat", "exp"], "strict_aud": True},
        )
        return claims["sub"]
    except (jwt.PyJWTError, ValueError, TypeError, OverflowError):
        raise _unauthorized() from None


def require_onboarding(token: str = Depends(_bearer)) -> None:
    if _decode(token, "onboarding") != "vehicle-prefill":
        raise _unauthorized()


def get_current_user(token: str = Depends(_bearer)) -> dict:
    subject = _decode(token, "access")
    if not subject.isascii() or not subject.isdecimal() or len(subject) > 19:
        raise _unauthorized()
    user_id = int(subject)
    if not 0 < user_id <= 2**63 - 1:
        raise _unauthorized()
    user = get_user_by_id(user_id)
    if user is None:
        raise _unauthorized()
    return user
