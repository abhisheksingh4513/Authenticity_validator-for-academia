from __future__ import annotations
import io
import os
from typing import BinaryIO
import boto3
from botocore.client import Config
from app.core.config import settings

# Get AWS credentials from settings (which loads from .env)
aws_access_key_id = settings.AWS_ACCESS_KEY_ID
aws_secret_access_key = settings.AWS_SECRET_ACCESS_KEY

print(f"🔑 AWS Credentials loaded: Access Key {'present' if aws_access_key_id else 'missing'}, Secret Key {'present' if aws_secret_access_key else 'missing'}")

_session = boto3.session.Session(
    aws_access_key_id=aws_access_key_id,
    aws_secret_access_key=aws_secret_access_key,
    region_name=settings.AWS_REGION
)

# Configure S3 client for AWS
# Use None for endpoint_url when using standard AWS S3
endpoint_url = settings.S3_ENDPOINT if settings.S3_ENDPOINT else None

s3 = _session.client(
    's3',
    endpoint_url=endpoint_url,
    region_name=settings.AWS_REGION,
    config=Config(signature_version='s3v4')
)

# Ensure bucket exists only when persistence is enabled (best-effort for dev)
if settings.PERSIST_FILES:
    try:
        s3.head_bucket(Bucket=settings.S3_BUCKET_NAME)
    except Exception:
        try:
            # For AWS, create bucket with appropriate location constraint
            if settings.AWS_REGION and settings.AWS_REGION != 'us-east-1':
                s3.create_bucket(
                    Bucket=settings.S3_BUCKET_NAME,
                    CreateBucketConfiguration={'LocationConstraint': settings.AWS_REGION}
                )
            else:
                s3.create_bucket(Bucket=settings.S3_BUCKET_NAME)
        except Exception as e:
            print(f"Could not create bucket {settings.S3_BUCKET_NAME}: {e}")


def upload_fileobj(fileobj: BinaryIO, key: str, persistent: bool) -> str:
    if not persistent:
        # Skip actual upload when persistence is disabled
        return key
    
    try:
        extra_args = {}
        s3.upload_fileobj(fileobj, settings.S3_BUCKET_NAME, key, ExtraArgs=extra_args)
        print(f"✅ Successfully uploaded file to S3: {key}")
        return key
    except Exception as e:
        print(f"❌ Failed to upload file to S3: {e}")
        # For now, still return the key so the rest of the process doesn't fail
        # In production, you might want to handle this differently
        raise Exception(f"S3 upload failed: {e}")


def download_fileobj(key: str) -> bytes:
    bio = io.BytesIO()
    s3.download_fileobj(settings.S3_BUCKET_NAME, key, bio)
    bio.seek(0)
    return bio.read()


def delete_object(key: str) -> None:
    s3.delete_object(Bucket=settings.S3_BUCKET_NAME, Key=key)


def generate_presigned_url(key: str, expires_in: int = 3600) -> str:
    try:
        return s3.generate_presigned_url(
            'get_object',
            Params={'Bucket': settings.S3_BUCKET_NAME, 'Key': key},
            ExpiresIn=expires_in
        )
    except Exception as e:
        print(f"❌ Failed to generate presigned URL for {key}: {e}")
        # Return a placeholder URL or raise exception
        return f"#presigned-url-error-{key}"
