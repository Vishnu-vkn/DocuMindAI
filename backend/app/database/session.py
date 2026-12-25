from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker , Session

from app.config import settings

from collections.abc import Iterator

engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine)

def get_db()->Iterator[Session]:
    with SessionLocal() as session:
        yield session

        