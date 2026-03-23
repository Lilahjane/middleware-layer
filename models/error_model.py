# models/error_model.py
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
import uuid

@dataclass
class ErrorResponse:
    """Standard error response structure."""
    error: bool = True
    error_id: Optional[str] = None
    error_type: str = ""
    error_message: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    source_url: Optional[str] = None

    def __post_init__(self):
        if self.error_id is None:
            self.error_id = f"err_{uuid.uuid4().hex[:8]}"

    def to_dict(self) -> dict:
        """Convert to dict, excluding None values."""
        return {k: v for k, v in self.__dict__.items() if v is not None}