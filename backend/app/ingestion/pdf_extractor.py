from pathlib import Path
from dataclasses import dataclass

import pymupdf

class InvalidPdfError(Exception):
    """The file could not be read as a usable PDF"""

@dataclass
class PageText:
    page_number:int
    text:str
    has_text:bool

def extract_pages(pdf_path:Path)->list[PageText]:
    try:
        document=pymupdf.open(pdf_path)
    except RuntimeError as error:
        raise InvalidPdfError('File could not be opened as PDF') from error

    with document:
        if document.needs_pass:
            raise InvalidPdfError("PDF is password-protected")
        if document.page_count==0:
            raise InvalidPdfError("PDF has no pages")

        pages:list[PageText]=[]
        for page_number,page in enumerate(document,start=1):
            text=page.get_text().strip()
            pages.append(PageText(page_number,text,has_text=bool(text)))
    return pages

