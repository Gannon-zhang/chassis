from __future__ import annotations

from pydantic import BaseModel


class StoredFile(BaseModel):
    """Metadata for a stored file."""

    id: str
    filename: str
    size: int
    content_type: str
    path: str
    url: str | None = None
