import cloudinary
import cloudinary.uploader
from fastapi import HTTPException, status

from app.core.config import settings


cloudinary.config(
    cloud_name=settings.CLOUDINARY_CLOUD_NAME,
    api_key=settings.CLOUDINARY_API_KEY,
    api_secret=settings.CLOUDINARY_API_SECRET,
    secure=True
)

# Raster formats only — SVG can carry scripts. HEIC/HEIF is what iPhones shoot.
ALLOWED_IMAGE_TYPES = {
    "image/jpeg", "image/png", "image/webp", "image/avif", "image/heic", "image/heif",
}
MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB


class CloudinaryService:

    @staticmethod
    async def upload_image(file):

        if file.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only JPG, PNG, WEBP, AVIF or HEIC images are allowed"
            )

        contents = await file.read(MAX_IMAGE_BYTES + 1)
        if len(contents) > MAX_IMAGE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="Image must be 10 MB or smaller"
            )

        try:
            result = cloudinary.uploader.upload(
                contents,
                folder="gearzi/products",
                resource_type="image",
                allowed_formats=["jpg", "jpeg", "png", "webp", "avif", "heic", "heif"],
            )
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image upload failed. Please try a different file."
            )

        return {
            "public_id": result["public_id"],
            "url": result["secure_url"]
        }

    @staticmethod
    async def delete_image(
        public_id: str
    ):

        return cloudinary.uploader.destroy(
            public_id
        )
