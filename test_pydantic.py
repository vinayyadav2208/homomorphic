
from pydantic import Field, BaseModel
from typing import List, Optional
from datetime import datetime

class VideoBase(BaseModel):
    title: str
    description: Optional[str] = None

class VideoResponse(VideoBase):
    id: str
    s3_url: str
    status: str
    owner_id: str
    created_at: datetime
    duplicate_of: Optional[str] = None
    similarity_score: Optional[float] = None

# Mock data from MongoDB
data = {
    "_id": "some-uuid",
    "title": "Hello",
    "s3_url": "s3://...",
    "status": "clean",
    "owner_id": "user-1",
    "created_at": datetime.utcnow()
}

try:
    v = VideoResponse(**data)
    print("Success")
except Exception as e:
    print(f"Error: {e}")
