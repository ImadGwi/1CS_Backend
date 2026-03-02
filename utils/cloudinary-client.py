import cloudinary
import cloudinary.uploader
from core.config import settings

cloudinary.config(
    cloudinary_url=settings.CLOUDINARY_URL,
    secure=True,  # forces HTTPS URLs
)