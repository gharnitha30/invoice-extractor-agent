
from pydantic import BaseModel
from typing import Optional


class UploadResponse(BaseModel):
    upload_id: str
    filename: str
    status: str
    message: str


class ErrorResponse(BaseModel):
    detail: str
