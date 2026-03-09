from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class VideoBase(BaseModel):
    title: str
    description: Optional[str] = None

class VideoCreate(VideoBase):
    filename: str
    s3_url: str

class VideoInDB(VideoBase):
    id: str = Field(alias="_id")
    filename: str
    s3_url: str
    owner_id: str
    status: str = "processing" # processing, clean, duplicate
    encrypted_fingerprint: Optional[str] = None # Serialized encrypted ckks vector
    created_at: datetime = Field(default_factory=datetime.utcnow)
    duplicate_of: Optional[str] = None
    similarity_score: Optional[float] = None

class VideoResponse(VideoBase):
    id: str
    s3_url: str
    status: str
    owner_id: str
    created_at: datetime
    duplicate_of: Optional[str] = None
    similarity_score: Optional[float] = None
