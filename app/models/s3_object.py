from dataclasses import dataclass

@dataclass
class S3Object:
    id: int
    key: str
    file_name: str
    bucket_name: str