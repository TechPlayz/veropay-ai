from fastapi import APIRouter, Depends

from app.services.auth_service import get_current_user
from app.services.fairness_v2 import Scenario, calculate_v2

router = APIRouter(prefix="/api/fairness", tags=["fairness"], dependencies=[Depends(get_current_user)])


@router.post("/simulate")
def simulate(baseline: Scenario, modified: Scenario):
    return {"baseline": calculate_v2(baseline), "modified": calculate_v2(modified)}
