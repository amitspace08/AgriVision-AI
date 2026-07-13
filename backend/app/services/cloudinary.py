import os
import uuid
import logging
from typing import Optional
from app.config import settings

logger = logging.getLogger(__name__)

# Initialize Cloudinary if credentials exist
CLOUDINARY_AVAILABLE = False
if settings.CLOUDINARY_CLOUD_NAME and settings.CLOUDINARY_API_KEY and settings.CLOUDINARY_API_SECRET:
    try:
        import cloudinary
        import cloudinary.uploader
        
        cloudinary.config(
            cloud_name=settings.CLOUDINARY_CLOUD_NAME,
            api_key=settings.CLOUDINARY_API_KEY,
            api_secret=settings.CLOUDINARY_API_SECRET,
            secure=True
        )
        CLOUDINARY_AVAILABLE = True
        logger.info("Cloudinary storage successfully configured and activated.")
    except Exception as e:
        logger.error(f"Failed to configure Cloudinary client: {e}. Falling back to local storage.")
else:
    logger.warning("Cloudinary credentials missing. Leaf images will be stored locally on the server disk.")

async def upload_image(file_bytes: bytes, filename: str) -> str:
    """Uploads file to Cloudinary or writes to local static directory, returning the URL."""
    if CLOUDINARY_AVAILABLE:
        try:
            # Run blocking Cloudinary upload in threadpool or execute sync
            # Using standard upload
            result = cloudinary.uploader.upload(
                file_bytes,
                folder="agrivision_scans",
                public_id=f"scan_{uuid.uuid4().hex[:12]}"
            )
            return result.get("secure_url")
        except Exception as e:
            logger.error(f"Cloudinary upload failed: {e}. Attempting local write as fallback.")
            # Fall through to local storage on error
            
    # Local storage fallback
    # Create static uploads directory
    static_dir = os.path.join(os.path.dirname(__file__), "..", "..", "static", "uploads")
    os.makedirs(static_dir, exist_ok=True)
    
    # Generate unique filename to avoid conflict
    ext = os.path.splitext(filename)[1] or ".jpg"
    unique_name = f"scan_{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(static_dir, unique_name)
    
    # Write file bytes
    with open(file_path, "wb") as f:
        f.write(file_bytes)
        
    # Return local relative URL
    return f"/static/uploads/{unique_name}"
