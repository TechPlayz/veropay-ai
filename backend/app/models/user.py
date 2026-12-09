import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class LoginRequest(BaseModel):
    email: str = Field(max_length=255)
    password: str = Field(min_length=6, max_length=72, repr=False)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value):
        value = value.strip().lower()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
            raise ValueError("Invalid email address.")
        return value

    @field_validator("password")
    @classmethod
    def validate_bcrypt_input(cls, value):
        if len(value.encode("utf-8")) > 72 or "\x00" in value:
            raise ValueError("Invalid password length.")
        return value


class RegisterRequest(LoginRequest):
    model_config = ConfigDict(extra="forbid")

    password: str = Field(min_length=8, max_length=72, repr=False)
    name: str = Field(min_length=1, max_length=120)
    phone: str = Field(max_length=32)
    vehicle_make: str | None = Field(default=None, max_length=100)
    vehicle_model: str | None = Field(default=None, max_length=100)
    vehicle_year: int | None = Field(default=None, ge=1900, le=2100)
    fuel_type: str | None = Field(default=None, max_length=30)
    mileage: float | None = Field(default=None, gt=0, le=500, allow_inf_nan=False)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value):
        if not value.strip():
            raise ValueError("Name is required.")
        return value.strip()

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, value):
        value = re.sub(r"[\s().-]", "", value)
        if not re.fullmatch(r"\+?[0-9]{7,15}", value):
            raise ValueError("Invalid phone number.")
        return value


class VehicleInfo(BaseModel):
    vehicle_make: str | None = None
    vehicle_model: str | None = None
    vehicle_year: int | None = None
    fuel_type: str | None = None
    mileage: float | None = None


class UserResponse(VehicleInfo):
    id: int
    name: str
    email: str
    phone: str | None = None
    created_at: datetime
    is_demo: bool = False


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
    extracted_vehicle: VehicleInfo | None = None


class UpdateVehicle(BaseModel):
    vehicle_make: str | None = Field(default=None, max_length=100)
    vehicle_model: str | None = Field(default=None, max_length=100)
    vehicle_year: int | None = Field(default=None, ge=1900, le=2100)
    fuel_type: str | None = Field(default=None, max_length=30)
    mileage: float | None = Field(default=None, gt=0, le=500, allow_inf_nan=False)
