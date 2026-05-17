from dotenv import load_dotenv
from imagekitio import ImageKit
import os

load_dotenv()

# v5 API: public_key is removed, url_endpoint is now base_url
imagekit = ImageKit(
    private_key=os.getenv("IMAGEKIT_PRIVATE_KEY"),
    base_url=os.getenv("IMAGEKIT_URL"),  # e.g. https://ik.imagekit.io/your_id
)

def upload_image_to_cloud(file_bytes: bytes, file_name: str) -> dict:
    """Sends binary data to ImageKit and returns the URL and File ID."""
    response = imagekit.files.upload(
        file=file_bytes,
        file_name=file_name,
    )

    # Return a dictionary so the route has both pieces of data
    return {
        "url": response.url,
        "file_id": response.file_id
    }

def delete_image_from_cloud(file_id: str):
    """Deletes the file from ImageKit servers."""
    # ImageKit v5 uses imagekit.files.delete()
    imagekit.files.delete(file_id)