from pathlib import Path

PDF_SIGNATURE=b"%PDF-"

class UploadValidationError(Exception):
    """An uploaded file failed a validation check."""

    def __init__(self, code:str, message:str)->None:
        super().__init__(message)
        self.code=code
        self.message=message

def validate_file_type(filename:str|None, content_type:str|None)->None:
    if not filename or Path(filename).suffix.lower()!=".pdf":
        raise UploadValidationError(
            "unsupported_file_type", "Only .pdf files are accepted."
        )

    if content_type!="application/pdf":
        raise UploadValidationError(
            "unsupported_file_type","The file must be sent as application/pdf."
        )

def validate_pdf_signature(data:bytes)->None:
    if not data.startswith(PDF_SIGNATURE):
        raise UploadValidationError(
            "invalid_pdf", "This file is not a valid PDF."
        )

def validate_size(size_bytes:int, max_bytes:int)->None:
    if  size_bytes>max_bytes:
        raise UploadValidationError(
            "file_too_large",f"The file is larger than the {max_bytes // (1024 * 1024)} MB limit.",
        )