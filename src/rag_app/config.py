from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    openai_api_key: str
    llm_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"

    chunk_size: int = 800
    chunk_overlap: int = 150
    top_k_results: int = 4

    faiss_index_path: str = "vectorstore/faiss_index"
    data_dir: str = "data"

    log_level: str = "INFO"
    environment: str = "development"

    external_api_key: str | None = None  # ex: clé OpenWeatherMap


settings = Settings()