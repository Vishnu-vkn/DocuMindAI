from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.routes import documents

app = FastAPI(title="DocuMind AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_methods=['GET','POST'],
)

@app.get("/health")
def health_check() -> dict[str,str]:
    return {"status":"ok"}

app.include_router(documents.router)
