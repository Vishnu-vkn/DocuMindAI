from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel , ConfigDict

class DocumentResponse(BaseModel):

    model_config=ConfigDict(from_attributes=True)
    
    id:UUID
    original_filename:str
    size_bytes:int
    page_count:int
    status:Literal["processing","ready","failed"]
    pages_without_text:list[int]
    created_at:datetime

