from fastapi import UploadFile , HTTPException

import cloudinary
from core.config import settings
import os
os.environ["CLOUDINARY_URL"] = settings.CLOUDINARY_URL

from cloudinary.uploader import upload

from error.exceptions import BadRequestException



async def uploadFileService(file: UploadFile):
    try:


        name, ext = os.path.splitext(file.filename)
        ext = ext.lower()

        allowed = [".jpg", ".jpeg", ".png", ".webp", ".gif", ".pdf"]
        # Read file into memory
        file_bytes = await file.read()

        if ext not in allowed:
            raise BadRequestException(detail="Unsupported file type")

        if len(file_bytes) > 10 * 1024 * 1024:
            raise BadRequestException(detail="File too large")

        # Upload to Cloudinary
        result = cloudinary.uploader.upload(
            file=file_bytes,
            folder="user_uploads",  
            resource_type="image", 
            format=file.filename.split(".")[-1],
            use_filename=True,
            unique_filename=True,
        )

        return {
            "url": result["secure_url"],
            "public_id": result["public_id"]
        }
    
    except BadRequestException as e:
        raise BadRequestException(detail=str(e))

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))