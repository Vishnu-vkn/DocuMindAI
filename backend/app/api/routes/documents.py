from datetime import datetime,timezone
from fastapi import APIRouter,HTTPException,UploadFile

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

router=APIRouter(
    prefix="/api/documents",tags=["documents"]
)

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
def upload_document(file:UploadFile)->DocumentResponse:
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
    return DocumentResponse(
        id=stored.document_id,
        original_filename=file.filename,
        size_bytes=len(data),
        page_count=len(pages),
        status="ready",
        pages_without_text=[p.page_number for p in pages if not p.has_text],
        created_at=datetime.now(timezone.utc),
    )

