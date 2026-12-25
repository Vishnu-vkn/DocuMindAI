from datetime import datetime,timezone
from fastapi import APIRouter,HTTPException,UploadFile,Depends

from app.api.schemas import DocumentResponse
from app.config import settings
from app.ingestion.pdf_extractor import InvalidPdfError,extract_pages, extract_pages_from_bytes
from app.ingestion.validation import(
    UploadValidationError,
    validate_file_type,
    validate_pdf_signature,
    validate_size
)

from app.services.file_storage import delete_file,save_pdf

from typing import Annotated
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.database.models import Document
from app.database.session import get_db


router=APIRouter(
    prefix="/api/documents",tags=["documents"]
)

DbSession = Annotated[Session, Depends(get_db)]


ERROR_STATUS_CODES={
    "unsupported_file_type":415,
    "file_too_large":413,
    "invalid_pdf":400
}

def to_http_error(error:UploadValidationError)->HTTPException:
    return HTTPException(
        status_code=ERROR_STATUS_CODES[error.code],
        detail={"code":error.code,"message":error.message}
    )

@router.post("",response_model=DocumentResponse,status_code=201)
def upload_document(file:UploadFile,db:DbSession)->DocumentResponse:
        # 1. Cheap checks first
    try:
        validate_file_type(file.filename,file.content_type)
        max_bytes=settings.max_upload_bytes
        data=file.file.read(max_bytes+1)
        validate_size(len(data),max_bytes)
        validate_pdf_signature(data)

    except UploadValidationError as error:
        raise to_http_error(error) from error

        # 2. Check that PyMuPDF can really read it, from memory (nothing saved yet)

    try:
        pages=extract_pages_from_bytes(data)

    except InvalidPdfError as error:
        raise to_http_error(UploadValidationError("invalid_pdf", str(error))) from error

        # 3. Only now is the file saved
    stored=save_pdf(data,settings.uploads_dir)

        # 4. Build the response
    document=Document(
        id=stored.document_id,
        original_filename=file.filename,
        size_bytes=len(data),
        page_count=len(pages),
        status="ready",
        pages_without_text=[p.page_number for p in pages if not p.has_text],
        created_at=datetime.now(timezone.utc),
    )

    try:
        db.add(document)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        delete_file(stored.path)  # don't leave a file without a record
        raise

    db.refresh(document)
    return DocumentResponse.model_validate(document)

@router.get("",response_model=list[DocumentResponse])
def list_documents(db:DbSession) -> list[DocumentResponse]:
    documents=db.scalars(
        select(Document).order_by(Document.created_at.desc())
    ).all()
    return [DocumentResponse.model_validate(document) for document in documents]

@router.get("/{document_id}",response_model=DocumentResponse)
def get_document(document_id:UUID,db:DbSession)->DocumentResponse:
    document = db.get(Document, document_id)
    if document is None:
        raise HTTPException(
            status_code=404,
            detail={"code":"document_not_found" , "message":"Document not found"},
        )

    return DocumentResponse.model_validate(document)
