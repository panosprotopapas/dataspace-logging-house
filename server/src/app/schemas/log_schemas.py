"""Pydantic models"""

from enum import Enum
from typing import Any, Dict

from pydantic import BaseModel, Field


class LogEntry(BaseModel):
    """Represents a log entry containing request and response data."""

    request: Dict[str, Any] = Field(description="The request data")
    response: Dict[str, Any] = Field(description="The response data")


class Choices(Enum):
    """Represents the possible types of log entries to be returned."""

    requests = "requests"
    responses = "responses"
    all = "all"
