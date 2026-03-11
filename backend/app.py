import os
import sys

# Add project root to path so 'cloud' and 'backend' are resolvable
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Video Copy Detection with HE", version="1.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from routes.auth import router as auth_router
from routes.video import router as video_router

app.include_router(auth_router)
app.include_router(video_router)


@app.on_event("startup")
async def startup_cleanup():
    """
    On every startup: remove any video records that have no plaintext_fingerprint.
    These are old/corrupted records from before the pipeline fix — keeping them
    would cause incorrect duplicate comparisons.
    """
    from database.mongodb_config.db import videos_collection
    result = await videos_collection.delete_many({"plaintext_fingerprint": None})
    if result.deleted_count > 0:
        print(f"[Startup] Cleaned up {result.deleted_count} old video records with missing fingerprints.")
    else:
        print("[Startup] No stale video records found — DB is clean.")


@app.get("/")
def read_root():
    return {"message": "Video Copy Detection API is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
