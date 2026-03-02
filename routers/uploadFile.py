from fastapi import APIRouter , File , UploadFile



from auth.auth import CurrentUser
from services import uploadFile

router = APIRouter(
    tags=["upload"],
)

@router.post("/upload")
async def upload_photo(
    # current_user : CurrentUser,
    file: UploadFile = File(...),
):
    return await uploadFile.uploadFileService(file)