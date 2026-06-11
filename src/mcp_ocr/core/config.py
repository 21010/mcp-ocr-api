from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="OCR_")

    host: str = "0.0.0.0"  # nosec B104
    port: int = 8000
    cors_origins: List[str] = ["*"]  # By default, allow all origins
    api_key: str | None = None

    max_file_size: int = 10 * 1024 * 1024  # 10 MB default
    intra_op_num_threads: int = 2
    inter_op_num_threads: int = 1
    max_concurrent_ocr: int = 1

    model_config = SettingsConfigDict(env_prefix="OCR_")


settings = Settings()
