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

## Sample Dataset Testing
To test the multi-view property of this application:
1. Take a single video segment (`video1.mp4`).
2. Re-encode the video with minor brightness adjustments, slight cropping, or logo insertion (`video1_duplicate.mp4`).
3. Upload `video1.mp4` -> The backend will process and identify it as `clean`.
4. Upload `video1_duplicate.mp4` -> The backend CNN extractor will extract spatially robust features, create a fingerprint, execute homomorphic operations, and successfully flag it as `duplicate` securely.
