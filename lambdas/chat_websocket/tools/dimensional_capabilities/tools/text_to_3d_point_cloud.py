from langchain_core.tools import tool
from typing import Annotated
from openai import OpenAI
import os
from dotenv import load_dotenv
import requests
from tools.dimensional_capabilities.utils.image_to_mesh import create_3d_model

load_dotenv()

def generate_image_from_text(description: str) -> str:
    """
    Generate an image using DALL-E based on the text description
    Returns the URL of the generated image
    """
    client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    response = client.images.generate(
        model="dall-e-2",
        prompt=description,
        size="512x512",
        n=1,
    )
    
    return response.data[0].url

def download_image(image_url: str) -> str:
    """
    Download an image from the given URL and save it to the local directory
    Returns the path to the downloaded image
    """
    try:
        print("Downloading image from URL: ", image_url)
        response = requests.get(image_url)  
        image_path = "image.png"
        with open(image_path, "wb") as f:
            f.write(response.content)
        print("Image downloaded, image_path: ", image_path)
        return image_path   
    except Exception as e:
        raise Exception(f"Error: {str(e)}")


@tool
def text_to_3d_point_cloud(description: Annotated[str, "The text description of what 3D object or scene you want to create"]) -> str:
    """
    Creates a 3D point cloud visualization from a text description. This tool handles the entire process
    of converting text to a 3D point cloud representation.

    Args:
        description (str): Describe what 3D object or scene you want to create (e.g., "a coffee cup", "a chair", "a car")

    Returns:
        dict: A dictionary containing the URL to the generated 3D point cloud visualization

    Example 1:
        Input: "Create a 3D point cloud of a coffee mug"
        Output: {
            "pointcloud_url": "https://example.com/pointcloud.ply"
        }

    Example 2:
        Input: "Create a 3D point cloud of a man in a red shirt"
        Output: {
            "pointcloud_url": "https://example.com/pointcloud.ply"
        }
    """
    image_path = None
    try:
        print("Generating image from text")
        image_url = generate_image_from_text(description)
        print("Image generated from DALL-E, image_url: ", image_url)
        image_path = download_image(image_url)
        print("Image downloaded, image_path: ", image_path)
        print("Generating 3D model and point cloud from image")
        results = create_3d_model(image_path, generate_pointcloud=True)
        print("3D model and point cloud generated:", results)
        return results
    except Exception as e:
        return f"Error: {str(e)}"
    finally:
        if image_path:
            os.remove(image_path)


# print(text_to_3d_point_cloud("A woman in a red dress standing in a field of flowers"))