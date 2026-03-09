import boto3
import os
from botocore.exceptions import NoCredentialsError
from dotenv import load_dotenv

load_dotenv()

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "mock_key")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "mock_secret")
AWS_REGION_NAME = os.getenv("AWS_REGION_NAME", "us-east-1")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME", "homomorphic-video-copy-detection")

s3_client = boto3.client(
    's3',
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=AWS_REGION_NAME
)

def upload_file_to_s3(file_path: str, object_name: str) -> str:
    """Uploads a file to S3 and returns the URL. Uses mock url if mock_key is used."""
    if AWS_ACCESS_KEY_ID == "mock_key":
        # Return mock S3 URI for local development/testing without real AWS credentials
        print(f"Mock S3 upload: {file_path} to {S3_BUCKET_NAME}/{object_name}")
        return f"s3://{S3_BUCKET_NAME}/{object_name}"
    
    try:
        s3_client.upload_file(file_path, S3_BUCKET_NAME, object_name)
        return f"s3://{S3_BUCKET_NAME}/{object_name}"
    except FileNotFoundError:
        print("The file was not found")
        return None
    except NoCredentialsError:
        print("Credentials not available")
        return None
