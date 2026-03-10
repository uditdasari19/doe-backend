from typing import Annotated, Union
from llm_utils.gemini import query_gemini_pro_1_5
import json
import base64
import requests
from PIL import Image
from io import BytesIO
import matplotlib.pyplot as plt
import matplotlib.patches as patches

def identify_and_show_objects(
    image_url: Annotated[str, "The URL of the image to identify objects in"],
    target_objects: Annotated[str, "What kind of objects to detect"] = "items",
    label_prompt: Annotated[str, "How to label the detected objects (optional)"] = "",
    temperature: Annotated[float, "Temperature for generation (0.0 to 1.0)"] = 1.0,
    show_plot: Annotated[bool, "Whether to display the plot"] = True
) -> str:
    """
    Identifies objects in an image and optionally displays them with bounding boxes.
    
    Args:
        image_url: URL of the image to analyze
        target_objects: Type of objects to detect
        label_prompt: Optional specific labeling instructions
        temperature: Controls randomness in generation (0.0 = deterministic, 1.0 = creative)
        show_plot: Whether to display the visualization plot
        
    Returns:
        JSON string containing detected objects with their bounding boxes and labels
    """
    try:
        # Load and process image
        if image_url.startswith(('http://', 'https://')):
            response = requests.get(image_url)
            image = Image.open(BytesIO(response.content))
        else:
            image = Image.open(image_url)

        # Get image dimensions
        width, height = image.size
        
        # Resize if image is too large (max dimension 640px)
        max_size = 640
        if width > max_size or height > max_size:
            scale = min(max_size / width, max_size / height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            image = image.resize((new_width, new_height))
            width, height = new_width, new_height

        # Convert image to base64
        buffered = BytesIO()
        image.save(buffered, format="PNG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode()

        # Construct prompt for Gemini
        prompt = f"""Detect {target_objects}, with no more than 20 items. 
        The image dimensions are {width}x{height} pixels.
        Output a json list where each entry contains:
        1. "box_2d": [ymin, xmin, ymax, xmax] coordinates where:
           - Values should be in range 0-1000 (normalized coordinates)
           - ymin must be less than ymax
           - xmin must be less than xmax
           - The box must ONLY contain the specific object
        2. "label": {label_prompt if label_prompt else 'a text label for the object'}

        Critical requirements:
        - Each box must contain exactly one object
        - Maximum 20 boxes
        - Labels must be accurate and specific
        """

        gemini_prompt = json.dumps([
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt,
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image_url
                        }
                    }
                ]
            }
        ])

        # Call Gemini Vision
        response = query_gemini_pro_1_5(gemini_prompt)
        
        # Extract JSON from response
        if "```json" in response:
            response = response.split("```json")[1].split("```")[0]
        
        # Parse and format the response
        parsed_response = json.loads(response)
        formatted_boxes = []
        
        for box in parsed_response:
            # Convert to 0-1000 range
            ymin, xmin, ymax, xmax = box["box_2d"]
            
            formatted_box = {
                "x": max(0, min(xmin * 1000 / width, 1000)),
                "y": max(0, min(ymin * 1000 / height, 1000)),
                "width": max(0, min((xmax - xmin) * 1000 / width, 1000)),
                "height": max(0, min((ymax - ymin) * 1000 / height, 1000)),
                "label": box["label"]
            }
            formatted_boxes.append(formatted_box)

        # Show detections if requested
        if show_plot:
            # Create figure and axes
            fig, ax = plt.subplots(1)
            ax.imshow(image)
            
            # Draw boxes and labels
            for detection in formatted_boxes:
                # Convert normalized coordinates back to pixel values
                x = detection["x"] * width / 1000
                y = detection["y"] * height / 1000
                w = detection["width"] * width / 1000
                h = detection["height"] * height / 1000
                
                rect = patches.Rectangle(
                    (x, y), w, h,
                    linewidth=2,
                    edgecolor='#3B68FF',  # Match React's blue color
                    facecolor='none'
                )
                
                ax.add_patch(rect)
                ax.text(
                    x, y - 5,
                    detection["label"],
                    color='#3B68FF',
                    fontsize=8,
                    bbox=dict(facecolor='white', alpha=0.8)
                )
            
            plt.axis('off')
            plt.show()

        return json.dumps(formatted_boxes, indent=2)

    except Exception as e:
        print(f"Error processing image: {str(e)}")
        if show_plot:
            plt.close()  # Clean up the figure if there's an error
        return json.dumps([])

# Example usage:
identify_and_show_objects("https://www.gstatic.com/aistudio/starter-apps/bounding-box/breakfast.jpg")