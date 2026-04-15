from pydantic import BaseModel
from typing import Optional, Dict, Any


class RequestMessage(BaseModel):
    """Schema for incoming request messages from the client"""
    command: str


class ResponseMessage(BaseModel):
    """Schema for outgoing response messages to the client"""
    type: str = "response"
    status_code: Optional[int] = None
    headers: Optional[Dict[str, Any]] = None
    body: Optional[str] = None
    error: Optional[str] = None


class ParsedRequest(BaseModel):
    """Schema for a parsed HTTP request"""
    method: str
    url: str
    headers: Dict[str, str] = {}
    data: Optional[str] = None
    json_data: Optional[Dict[str, Any]] = None
