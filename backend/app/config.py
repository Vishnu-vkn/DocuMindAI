from pydantic_settings import BaseSettings,SettingsConfigDict
from pathlib import Path
# config.py is in backend/app/, so parents[2] is the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    app_name:str="DocuMind AI API"
    allowed_origins:list[str]=["http://localhost:5173"]
    storage_dir:Path=PROJECT_ROOT/"storage"
    max_upload_mb:int=20
    database_url:str

    model_config=SettingsConfigDict(env_file=".env")
  

    @property
    def max_upload_bytes(self)->int:
        return self.max_upload_mb*1024*1024

    @property
    def uploads_dir(self) -> Path:
        return self.storage_dir / "uploads"
    
settings=Settings()


