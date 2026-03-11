import cv2
import os
import sys
import uuid
import numpy as np

# Ensure project root is on path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from ML_models.CNN_feature_extractor.cnn_extractor import extract_features_from_image
from backend.encryption.he_manager import he_manager
from backend.database.mongodb_config.db import videos_collection


def extract_key_frames(video_path: str, num_frames: int = 5) -> list:
    """Extract equidistant frames from a video file, saved as temp jpgs."""
    frames = []
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if total_frames == 0:
        cap.release()
        return frames

    step = max(total_frames // num_frames, 1)

    for i in range(num_frames):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i * step)
        success, frame = cap.read()
        if success:
            temp_path = f"temp_frame_{uuid.uuid4()}_{i}.jpg"
            cv2.imwrite(temp_path, frame)
            frames.append(temp_path)

    cap.release()
    return frames


async def process_video_pipeline(video_id: str, file_path: str):
    """
    Full pipeline for a newly uploaded video:
      1. Extract key frames
      2. CNN feature extraction per frame
      3. Average-pool → single video fingerprint (unit-normalized)
      4. Encrypt fingerprint with CKKS (for HE demonstration)
      5. Encode plaintext fingerprint (for reliable comparison)
      6. Compare against all existing CLEAN videos using plaintext cosine similarity
      7. Mark as DUPLICATE (score > 0.85) or CLEAN
      8. Persist results to MongoDB
    """
    try:
        print(f"[Pipeline] Starting for video_id={video_id}")

        # ── Step 1: Extract key frames ──────────────────────────────────
        frame_paths = extract_key_frames(file_path, num_frames=5)
        if not frame_paths:
            raise Exception("No frames could be extracted — video may be corrupt or empty.")

        # ── Step 2 & 3: CNN feature extraction + average pooling ────────
        video_features = []
        for frame_path in frame_paths:
            try:
                feats = extract_features_from_image(frame_path)
                video_features.append(feats)
            except Exception as fe:
                print(f"[Pipeline] Frame feature error: {fe}")
            finally:
                if os.path.exists(frame_path):
                    os.remove(frame_path)

        if not video_features:
            raise Exception("Feature extraction failed on all frames.")

        # Average-pool across frames → single fingerprint, then unit-normalize
        raw_fingerprint = np.mean(video_features, axis=0)
        norm = np.linalg.norm(raw_fingerprint)
        video_fingerprint = raw_fingerprint / norm if norm > 0 else raw_fingerprint
        print(f"[Pipeline] Fingerprint shape={video_fingerprint.shape}, norm~{np.linalg.norm(video_fingerprint):.4f}")

        # ── Step 4: Encrypt with CKKS (HE demonstration) ────────────────
        encrypted_fingerprint = he_manager.encrypt_vector(video_fingerprint)

        # ── Step 5: Encode plaintext fingerprint (for comparison) ────────
        plaintext_fingerprint = he_manager.encode_plaintext(video_fingerprint)

        # ── Step 6: Compare against existing CLEAN videos ───────────────
        # Only query videos that have already been processed (status=clean)
        # and have a valid plaintext_fingerprint stored.
        # IMPORTANT: Exclude the current video itself (it is still "processing").
        existing_clean = await videos_collection.find(
            {"status": "clean", "plaintext_fingerprint": {"$ne": None}, "_id": {"$ne": video_id}}
        ).to_list(1000)

        duplicate_of = None
        max_similarity = 0.0

        for existing in existing_clean:
            stored_b64 = existing.get("plaintext_fingerprint")
            if not stored_b64:
                continue
            try:
                score = he_manager.plaintext_cosine_similarity(video_fingerprint, stored_b64)
                print(f"[Pipeline] vs {existing['_id']}: similarity={score:.4f}")
                if score > max_similarity:
                    max_similarity = score
                    duplicate_of = existing["_id"]
            except Exception as ce:
                print(f"[Pipeline] Comparison error with {existing.get('_id')}: {ce}")
                continue

        # ── Step 7: Threshold check ──────────────────────────────────────
        # 0.85 = 85% cosine similarity threshold.
        # Same video re-encoded/compressed will score ≥ 0.95.
        # Completely different videos typically score < 0.50.
        THRESHOLD = 0.85
        is_duplicate = max_similarity >= THRESHOLD
        print(f"[Pipeline] max_similarity={max_similarity:.4f}, is_duplicate={is_duplicate}")

        # ── Step 8: Update MongoDB ───────────────────────────────────────
        await videos_collection.update_one(
            {"_id": video_id},
            {"$set": {
                "status": "duplicate" if is_duplicate else "clean",
                "encrypted_fingerprint": encrypted_fingerprint,
                "plaintext_fingerprint": plaintext_fingerprint,
                "duplicate_of": duplicate_of if is_duplicate else None,
                "similarity_score": round(max_similarity, 4) if max_similarity > 0 else None,
            }}
        )
        print(f"[Pipeline] Done — video_id={video_id}, status={'duplicate' if is_duplicate else 'clean'}")

    except Exception as e:
        print(f"[Pipeline] ERROR for video_id={video_id}: {e}")
        await videos_collection.update_one(
            {"_id": video_id},
            {"$set": {"status": "error"}}
        )
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)
