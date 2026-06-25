from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    status
)

from app.dependencies.admin_dependencies import (
    require_admin_role
)

from app.services.cloudinary_service import (
    CloudinaryService
)

router = APIRouter(
    prefix="/upload",
    tags=["Uploads"]
)


@router.post(
    "/image",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin_role)]
)
async def upload_image(
    file: UploadFile = File(...)
):
    return await CloudinaryService.upload_image(
        file
    )