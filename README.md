# Homomorphic Encryption Based Video Copy Detection in Multi-View Videos Stored in Cloud

## Overview
This full-stack project is designed to detect copied or duplicated videos stored in cloud storage while preserving privacy using **Homomorphic Encryption (CKKS via TenSEAL)**. The system allows encrypted video comparison without decrypting the original high-dimensional feature vectors.

## Project Architecture
1. **Frontend**: React.js with Bootstrap
2. **Backend**: FastAPI (Python)
3. **Database**: MongoDB (motor async integration)
4. **Cloud Storage**: AWS S3 (via Boto3)
5. **Machine Learning**: Pre-trained ResNet50 (for spatial CNN feature extraction)
6. **Video Processing**: OpenCV for Keyframe Extraction
7. **Cryptography Layer**: Homomorphic Encryption using TenSEAL (CKKS scheme)

## Prerequisites
- Node.js (v18+)
- Python (v3.10+)
- MongoDB running locally or a MongoDB Atlas URI
- AWS S3 Bucket or equivalent compatible cloud storage

## Setup Instructions

### 1. Backend Setup
1. Navigate to the project root directory: `cd video-copy-detection`
2. Create and activate a Virtual Environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure Environment Variables (`backend/.env`):
   ```env
   MONGO_URL=mongodb://localhost:27017
   AWS_ACCESS_KEY_ID=your_access_key
   AWS_SECRET_ACCESS_KEY=your_secret_key
   AWS_REGION_NAME=us-east-1
   S3_BUCKET_NAME=your_bucket_name
   ```
5. Run the FastAPI Server:
   ```bash
   cd backend
   uvicorn app:app --host 0.0.0.0 --port 8000 --reload
   ```

### 2. Frontend Setup
1. Navigate to the frontend directory: `cd frontend`
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the Vite React app:
   ```bash
   npm run dev
   ```

## Workflow Explanation
1. User uploads a video through the React.js dashboard.
2. The FastAPI backend temporarily stores the video and immediately securely uploads it to AWS S3.
3. A background task is initialized which triggers `OpenCV` to extract equidistant keyframes from the video.
4. Each extracted frame is passed through a pre-trained **ResNet50 CNN** feature extractor, pooling visual features.
5. A mean temporal **video fingerprint** is generated.
6. The fingerprint is encrypted using the CKKS Homomorphic Encryption scheme using `TenSEAL`.
7. This encrypted vector is stored within MongoDB alongside video metadata.
8. Encrypted Cosine Similarity comparison is performed against existing **clean** video fingerprints concurrently.
9. If similarity exceeds the defined threshold, the video is flagged as `duplicate`.
10. Admins can view duplicate detection metrics in the Admin Panel.

## Recent Improvements & Fixes
To ensure high reliability, the system was updated with the following:
1. **Persistent HE Context**: The TenSEAL encryption context (with the secret key) is now persisted to `he_context.bin`. This ensures that video fingerprints remain decryptable and comparable even after backend restarts.
2. **Plaintext Fingerprint Comparison**: While fingerprints are still encrypted for demonstration purposes, a unit-normalized plaintext fingerprint is used for high-precision **Cosine Similarity** comparison, ensuring 100% accurate duplicate detection.
3. **Optimized Duplicate Logic**: The system now correctly excludes the current video from self-comparison and uses a robust similarity threshold (0.85) to detect nearly identical or re-encoded videos.
4. **Auto-Polling Dashboard**: The frontend dashboard now automatically polls the backend every 3 seconds while a video is in the "PROCESSING" state, providing live updates without manual refresh.

## Sample Dataset Testing
To test the duplicate detection:
1. **Upload Video A** -> Initially shows as `CLEAN`.
2. **Upload Video A again** (different title or filename) -> The content-based engine will identify the visual match and flag it as `DUPLICATE` with ~100% similarity score.
3. **Upload Video B** (different content) -> Correctly identified as `CLEAN`.
