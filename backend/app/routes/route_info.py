from fastapi import APIRouter, Depends, HTTPException, Request

from app.limits import limit_request
from app.schemas import RouteInfoRequest, RouteInfoResponse
from app.services.auth_service import get_current_user
from app.services.location_service import LocationServiceError, LocationUnavailableError, get_route_info

router = APIRouter(prefix="/api/route-info", tags=["route-info"])


@router.post("", response_model=RouteInfoResponse)
def route_info(payload: RouteInfoRequest, request: Request,
               current_user: dict = Depends(get_current_user)):
    limit_request(request, "route", 10, 60, current_user["id"])
    try:
        return get_route_info(pickup=payload.pickup, dropoff=payload.dropoff)
    except LocationUnavailableError:
        raise HTTPException(503, "Route lookup is unavailable. Enter the route details manually.") from None
    except LocationServiceError:
        raise HTTPException(502, "Route lookup failed. Check the locations or enter the details manually.") from None
