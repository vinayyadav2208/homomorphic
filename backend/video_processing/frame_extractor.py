import cv2
import os
import sys
import numpy as np

# Ensure sys in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from ML_models.CNN_feature_extractor.cnn_extractor import extract_features_from_image
from backend.encryption.he_manager import he_manager
from backend.database.mongodb_config.db import videos_collection

def extract_key_frames(video_path: str, num_frames: int = 5) -> list:
    """Extract equidistant frames from a video."""
    frames = []
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    if total_frames == 0:
        return frames
        
    step = max(total_frames // num_frames, 1)
    
    for i in range(num_frames):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i * step)
        success, frame = cap.read()
        if success:
            temp_path = f"temp_frame_{i}.jpg"
            cv2.imwrite(temp_path, frame)
            frames.append(temp_path)
            
    cap.release()
    return frames

async def process_video_pipeline(video_id: str, file_path: str):
    try:
        print(f"Starting processing pipeline for video {video_id}")
        
        # Step 2: Extract Key Frames
        frame_paths = extract_key_frames(file_path, num_frames=5)
        
        # Step 3 & 4: CNN feature extraction & video fingerprinting
        video_features = []
        for frame_path in frame_paths:
            feats = extract_features_from_image(frame_path)
            video_features.append(feats)
            os.remove(frame_path) # Cleanup temp frames
            
        if not video_features:
            raise Exception("No frames extracted")
            
        # Average feature pooling to create single video fingerprint
        video_fingerprint = np.mean(video_features, axis=0)
        
        # Step 5: Encrypt fingerprint
        encrypted_fingerprint = he_manager.encrypt_vector(video_fingerprint)
        
        # Step 6 & 7 & 8: Perform encrypted comparison with existing videos
        all_videos = await videos_collection.find({"status": "clean"}).to_list(1000)
        
        duplicate_of = None
        max_similarity = -1.0
        
        for existing_video in all_videos:
            if existing_video.get("encrypted_fingerprint"):
                score = he_manager.compute_encrypted_cosine_similarity(
                    encrypted_fingerprint, 
                    existing_video["encrypted_fingerprint"]
                )
                if score > max_similarity:
                    max_similarity = score
                    duplicate_of = existing_video["_id"]
                    
        # Step 9: Check threshold (e.g. 0.90)
        is_duplicate = False
        if max_similarity > 0.90:
            is_duplicate = True
            
        # Update Database
        await videos_collection.update_one(
            {"_id": video_id},
            {"$set": {
                "status": "duplicate" if is_duplicate else "clean",
                "encrypted_fingerprint": encrypted_fingerprint,
                "duplicate_of": duplicate_of if is_duplicate else None,
                "similarity_score": max_similarity if max_similarity > 0 else None
            }}
        )
        
    except Exception as e:
        print(f"Error processing video {video_id}: {e}")
        await videos_collection.update_one(
            {"_id": video_id},
            {"$set": {"status": "error"}}
        )
    finally:
        # Cleanup
        if os.path.exists(file_path):
            os.remove(file_path)
