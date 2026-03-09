from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from typing import List
from backend.models.video import VideoResponse, VideoInDB
from backend.database.mongodb_config.db import videos_collection
# Navigate up to access cloud module from backend root
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from cloud.s3_storage.s3_utils import upload_file_to_s3
from backend.video_processing.frame_extractor import process_video_pipeline
import os
import uuid
from datetime import datetime

router = APIRouter(prefix="/videos", tags=["videos"])

@router.post("/upload", response_model=VideoResponse)
async def upload_video(
    background_tasks: BackgroundTasks,
    title: str = Form(...),
    description: str = Form(None),
    owner_id: str = Form(...),
    file: UploadFile = File(...)
):
    # Save file locally temporarily
    temp_file_path = f"temp_{uuid.uuid4()}_{file.filename}"
    with open(temp_file_path, "wb") as buffer:
        buffer.write(await file.read())
    
    # Upload to S3
    s3_object_name = f"videos/{uuid.uuid4()}_{file.filename}"
    s3_url = upload_file_to_s3(temp_file_path, s3_object_name)
    
    if not s3_url:
        os.remove(temp_file_path)
        raise HTTPException(status_code=500, detail="Failed to upload video to cloud storage")
    
    # Create DB record
    video_id = str(uuid.uuid4())
    new_video = VideoInDB(
        _id=video_id,
        title=title,
        description=description,
        filename=file.filename,
        s3_url=s3_url,
        owner_id=owner_id,
        status="processing",
        created_at=datetime.utcnow()
    )
    
    await videos_collection.insert_one(new_video.dict(by_alias=True))
    
    # Trigger background task for processing, encryption, and matching
    background_tasks.add_task(process_video_pipeline, video_id, temp_file_path)
    
    return new_video

@router.get("/user/{user_id}", response_model=List[VideoResponse])
async def get_user_videos(user_id: str):
    videos = await videos_collection.find({"owner_id": user_id}).to_list(100)
    return videos

@router.get("/admin/all", response_model=List[VideoResponse])
async def get_all_videos():
    videos = await videos_collection.find().to_list(1000)
    return videos
