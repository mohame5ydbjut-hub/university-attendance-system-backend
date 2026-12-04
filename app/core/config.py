from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    server_host: str = "127.0.0.1"
    server_port: int = 8000
    database_url: str = "sqlite:///./demo.db"
    secret_key: str = "demo-only-secret-change-me"
    jwt_secret_key: str = "demo-only-jwt-secret-change-me"
    jwt_algorithm: str = "HS256"
    demo_mode: bool = True
    allowed_origins: str = "http://127.0.0.1:5173,http://localhost:5173"
    login_rate_limit: int = 10
    login_rate_window_seconds: int = 60


settings = Settings()
