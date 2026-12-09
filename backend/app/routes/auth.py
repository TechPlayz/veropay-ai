from fastapi import APIRouter, Depends, Form, HTTPException, Request


from app.limits import limit_request
from app.models.user import AuthResponse, LoginRequest, RegisterRequest, UpdateVehicle, UserResponse
from app.services import auth_service, user_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/onboarding")
def start_onboarding(request: Request):
    limit_request(request, "onboarding", 10, 600)
    return {"access_token": auth_service.create_onboarding_token(),
            "expires_in": auth_service.ONBOARDING_SECONDS}


@router.post("/register", response_model=AuthResponse, status_code=201)
def register(request: Request, submitted: RegisterRequest = Form()):
    limit_request(request, "register", 6, 600)
    try:
        user = user_service.create_user(
            **submitted.model_dump(exclude={"password"}),
            password_hash=auth_service.password_hash(submitted.password),
        )
    except ValueError:
        raise HTTPException(409, "Email or phone already exists.") from None
    return {"access_token": auth_service.create_access_token(user["id"]), "user": user}


@router.post("/login", response_model=AuthResponse)
def login(request: Request, credentials: LoginRequest):
    limit_request(request, "login", 12, 300)
    user = user_service.get_user_by_email(credentials.email)
    if not user or not user.get("password_hash") or not auth_service.verify_password(
        credentials.password, user["password_hash"]
    ):
        raise HTTPException(401, "Invalid email or password.",
                            headers={"WWW-Authenticate": "Bearer"})
    return {"access_token": auth_service.create_access_token(user["id"]), "user": user}


@router.get("/me", response_model=UserResponse)
def me(current_user: dict = Depends(auth_service.get_current_user)):
    return current_user


@router.patch("/vehicle", response_model=UserResponse)
def update_vehicle(vehicle: UpdateVehicle, current_user: dict = Depends(auth_service.get_current_user)):
    return user_service.update_vehicle(current_user["id"], vehicle)
