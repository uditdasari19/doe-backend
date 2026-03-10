from langchain_core.tools import tool
from typing import Annotated
import requests
import os
from tools.dimensional_capabilities.utils.image_to_mesh import create_3d_model

def download_image(image_url: str) -> str:
    """
    Download an image from the given URL and save it to the local directory
    Returns the path to the downloaded image
    """
    response = requests.get(image_url)  
    image_path = "image.png"
    with open(image_path, "wb") as f:
        f.write(response.content)
    return image_path

@tool
def image_to_3d_point_cloud(image_url: Annotated[str, "The URL of the image to convert to a 3D point cloud"]) -> str:
    """
    Creates a 3D point cloud visualization from an image URL. This tool handles the process
    of downloading the image and converting it to a 3D point cloud representation.

    Args:
        image_url (str): URL of the image to convert to a 3D point cloud

    Returns:
        dict: A dictionary containing the URL to the generated 3D point cloud visualization

    Example 1:
        Input: "https://example.com/coffee-mug.jpg"
        Output: {
            "pointcloud_url": "https://example.com/pointcloud.ply"
        }

    Example 2:
        Input: "https://example.com/chair.png"
        Output: {
            "pointcloud_url": "https://example.com/pointcloud.ply"
        }
    """
    image_path = None
    try:
        print("Downloading image from URL:", image_url)
        image_path = download_image(image_url)
        print("Image downloaded, image_path:", image_path)
        print("Generating 3D model and point cloud from image")
        results = create_3d_model(image_path, generate_pointcloud=True)
        print("3D model and point cloud generated:", results)
        return results
    except Exception as e:
        return f"Error: {str(e)}"
    finally:
        if image_path:
            os.remove(image_path)
