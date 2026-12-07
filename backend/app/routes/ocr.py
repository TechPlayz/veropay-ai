from io import BytesIO

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from PIL import Image
from pydantic import BaseModel

from app.config import request_settings
from app.limits import limit_request
from app.models.user import VehicleInfo
from app.services.auth_service import get_current_user, require_onboarding
from app.services.ocr_service import OCRProcessingError, OCRUnavailableError, extract_ride_values
from app.services.vehicle_service import extract_vehicle_info

router = APIRouter(prefix="/ocr", tags=["ocr"])
IMAGE_FORMATS = ("PNG", "JPEG", "WEBP")


class RideOCRResponse(BaseModel):
    fare: float | None = None
    distance: float | None = None
    duration: int | None = None


def _validated_image(upload: UploadFile) -> bytes:
    settings = request_settings.get()
    source = upload.file.read(settings.upload_bytes + 1)
    if len(source) > settings.upload_bytes:
        raise HTTPException(413, "The image exceeds the upload limit.")
    if (upload.content_type == "application/pdf" or (upload.filename or "").lower().endswith(".pdf")
            or source.lstrip().startswith(b"%PDF-")):
        raise HTTPException(415, "PDF uploads are unavailable. Choose a PNG, JPEG or WebP image.")
    try:
        with Image.open(BytesIO(source), formats=IMAGE_FORMATS) as image:
            width, height = image.size
            if max(width, height) > settings.image_dimension or width * height > settings.image_pixels:
                raise HTTPException(413, "The image exceeds the allowed dimensions.")
            if getattr(image, "is_animated", False):
                raise HTTPException(415, "Choose a single-frame image.")
            with image.convert("RGB") as clean, BytesIO() as encoded:
                clean.info.clear()
                clean.save(encoded, format="PNG")
                return encoded.getvalue()
    except (Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise HTTPException(413, "The image exceeds the allowed dimensions.") from None
    except (OSError, ValueError, SyntaxError, OverflowError):
        raise HTTPException(415, "Choose a valid PNG, JPEG or WebP image.") from None


@router.post("/ride", response_model=RideOCRResponse)
def ocr_ride(request: Request, file: UploadFile = File(...),
             current_user: dict = Depends(get_current_user)):
    limit_request(request, "ride_ocr", 8, 60, current_user["id"])
    try:
        return extract_ride_values(_validated_image(file))
    except OCRUnavailableError:
        raise HTTPException(503, "Local OCR is unavailable. Enter the ride details manually.") from None
    except OCRProcessingError:
        raise HTTPException(422, "Text could not be extracted from the image.") from None


@router.post("/vehicle", response_model=VehicleInfo, dependencies=[Depends(require_onboarding)])
def ocr_vehicle(request: Request, file: UploadFile = File(...)):
    limit_request(request, "vehicle_ocr", 6, 600)
    try:
        return extract_vehicle_info(_validated_image(file))
    except OCRUnavailableError:
        raise HTTPException(503, "Local OCR is unavailable. Enter vehicle details manually.") from None
    except OCRProcessingError:
        raise HTTPException(422, "Text could not be extracted from the image.") from None
