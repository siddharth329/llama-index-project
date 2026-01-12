from typing import Literal
from dataclasses import dataclass
from datetime import datetime

from app.models.s3_object import S3Object

@dataclass
class Resource:
    id: int
    resource_type: Literal['PDF', 'URL', 'WORD_DOCUMENT', 'IMAGE', 'TEXT_FILE']
    name: str
    s3_object: S3Object | None
    created_at: datetime
    updated_at: datetime | None