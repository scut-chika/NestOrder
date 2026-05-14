from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    extraction_api_url: str = "https://api.siliconflow.cn/v1/chat/completions"
    extraction_api_key: str = ""
    extraction_model: str = "deepseek-ai/DeepSeek-V3"

    local_model_base_url: str = "http://localhost:6006/v1"
    local_model_api_key: str = "EMPTY"
    local_model_name: str = "local-model"

    result_dir: str = "results"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()

