from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query

from app.services import auth_service, dashboard_service

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("")
def dashboard(start: date | None = None, end: date | None = None,
              platform: str | None = Query(default=None, max_length=100),
              current_user: dict = Depends(auth_service.get_current_user)):
    if start and end and start > end:
        raise HTTPException(422, "The start date must be before or equal to the end date.")
    return dashboard_service.get_dashboard(current_user["id"], start, end, platform)
