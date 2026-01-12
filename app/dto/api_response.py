from typing import Any
from dataclasses import dataclass


@dataclass
class ApiResponse:
    status: str
    data: Any = None
    message: str | None = None

    def __str__(self):
        return {
            'data': self.data,
            'message': self.message,
            'status': self.status,
        }