from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):
    app_name:str="DocuMind AI API"
    allowed_origins:list[str]=["http://localhost:5173"]

    model_config=SettingsConfigDict(env_file=".env")

settings=Settings()


