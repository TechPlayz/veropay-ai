from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field

from app.services.auth_service import get_current_user
from app.services.earnings_models import get_models, review_jobs
from app.services.job_service import get_all_jobs

router = APIRouter(prefix="/api/intelligence", tags=["intelligence"])


class PredictionRequest(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    platform: Literal["Uber", "Rapido", "Swiggy", "Zomato", "Blinkit", "Porter", "Other"]
    period: Literal["Morning", "Afternoon", "Evening", "Night"]
    distance: float = Field(ge=0.1, le=200)
    minutes: float = Field(ge=1, le=360)
    costs: float = Field(ge=0, le=10000)


@router.get("/anomalies")
def anomalies(current_user: dict = Depends(get_current_user)):
    models = get_models()
    return {"method": models.methods["anomaly"], "metrics": models.metrics,
            "records": review_jobs(get_all_jobs(current_user["id"]), models)}


@router.post("/prediction", dependencies=[Depends(get_current_user)])
def prediction(scenario: PredictionRequest):
    models = get_models()
    result = models.predictions([scenario.model_dump()])[0]
    outside_training = not (1.5 <= scenario.distance <= 20 and 14 <= scenario.minutes <= 81
                            and scenario.costs <= 125)
    return {"method": models.methods["prediction"], "metrics": models.metrics,
            "predicted_net": round(result, 2), "outside_training_range": outside_training}
