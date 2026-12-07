from contextvars import ContextVar
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping


@dataclass(frozen=True)
class Settings:
    database_path: Path | None
    jwt_secret: str = field(repr=False)
    token_minutes: int = 60
    cors_origins: tuple[str, ...] = ("http://localhost:5173",)
    upload_bytes: int = 5 * 1024 * 1024
    image_dimension: int = 4096
    image_pixels: int = 12_000_000
    provider_timeout: int = 8
    ocr_model_dir: Path | None = None
    ors_key: str = field(default="", repr=False)
    weather_enabled: bool = False
    gemini_key: str = field(default="", repr=False)
    gemini_model: str = "gemini-2.0-flash"

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> "Settings":
        def integer(name, default, minimum, maximum):
            try:
                value = int(env.get(name, str(default)))
            except ValueError:
                value = 0
            if not minimum <= value <= maximum:
                raise RuntimeError(f"{name} must be between {minimum} and {maximum}.")
            return value

        weather = env.get("VEROPAY_WEATHER_ENABLED", "false").lower()
        if weather not in {"true", "false"}:
            raise RuntimeError("VEROPAY_WEATHER_ENABLED must be true or false.")
        path = env.get("VEROPAY_DATABASE_PATH", "").strip()
        model_path = env.get("VEROPAY_OCR_MODEL_DIR", "").strip()
        return cls(
            database_path=Path(path) if path else None,
            jwt_secret=env.get("VEROPAY_JWT_SECRET", ""),
            token_minutes=integer("VEROPAY_JWT_EXPIRE_MINUTES", 60, 5, 1440),
            cors_origins=tuple(origin.strip() for origin in
                               env.get("VEROPAY_CORS_ORIGINS", "http://localhost:5173").split(",")
                               if origin.strip()),
            upload_bytes=integer("VEROPAY_UPLOAD_BYTES", 5 * 1024 * 1024, 1024, 16 * 1024 * 1024),
            image_dimension=integer("VEROPAY_IMAGE_DIMENSION", 4096, 64, 8192),
            image_pixels=integer("VEROPAY_IMAGE_PIXELS", 12_000_000, 4096, 24_000_000),
            provider_timeout=integer("VEROPAY_PROVIDER_TIMEOUT_SECONDS", 8, 1, 15),
            ocr_model_dir=Path(model_path) if model_path else None,
            ors_key=env.get("ORS_API_KEY", ""),
            weather_enabled=weather == "true",
            gemini_key=env.get("GEMINI_API_KEY", ""),
            gemini_model=env.get("GEMINI_MODEL", "gemini-2.0-flash"),
        )

    def validate(self) -> None:
        secret = self.jwt_secret
        if (len(secret.encode("utf-8")) < 32 or len(set(secret)) < 12
                or secret != secret.strip()
                or any(marker in secret.lower() for marker in ("placeholder", "change-me", "replace-me"))):
            raise RuntimeError("Set VEROPAY_JWT_SECRET to dedicated random signing material of at least 32 bytes.")
        if self.database_path is None:
            raise RuntimeError("Set VEROPAY_DATABASE_PATH to an explicit SQLite file path.")
        if "*" in self.cors_origins:
            raise RuntimeError("Configure explicit VEROPAY_CORS_ORIGINS.")


request_settings: ContextVar[Settings] = ContextVar("request_settings")
