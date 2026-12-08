import uuid
from dataclasses import dataclass
from pathlib import Path


@dataclass
class StoredFile:
    document_id: uuid.UUID
    path: Path

def save_pdf(data: bytes, storage_dir: Path) -> StoredFile:
    storage_dir.mkdir(parents=True, exist_ok=True)

    document_id = uuid.uuid4()
    path = storage_dir / f"{document_id}.pdf"

    if path.resolve().parent != storage_dir.resolve():
        raise ValueError("Refusing to write outside the storage directory.")

    # "xb": create a new file for writing bytes; fails if it already exists.
    with open(path, "xb") as file:
        file.write(data)

    return StoredFile(document_id=document_id, path=path)

def delete_file(path:Path)->None:
    path.unlink(missing_ok=True)
