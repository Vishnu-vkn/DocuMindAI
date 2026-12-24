import uuid
from datetime import datetime

from sqlalchemy import ARRAY, DateTime, Integer
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    original_filename: Mapped[str]
    size_bytes: Mapped[int]
    page_count: Mapped[int]
    status: Mapped[str]
    pages_without_text: Mapped[list[int]] = mapped_column(ARRAY(Integer))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    