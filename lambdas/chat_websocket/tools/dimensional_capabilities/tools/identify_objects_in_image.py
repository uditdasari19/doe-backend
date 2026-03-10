from typing import Annotated
from ultralytics import YOLO
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import json
import requests
from PIL import Image
from io import BytesIO
from s3_utils import upload_blob_to_s3
import uuid
from langchain_core.tools import tool
import matplotlib
matplotlib.use('Agg')  # Must be before any other matplotlib imports

CONFIDENCE_THRESHOLD = 0.25
MODEL_NAME = "yolov8n.pt"
TARGET_OBJECTS = None

@tool
def identify_objects_in_image(
    image_url: Annotated[str, "The URL of the image to identify objects in"],
    # target_objects: Annotated[list[str], "List of object classes to detect"] = None,
) -> str:
    """
    Detects and visualizes objects in an image. This tool is useful when you need to:
    - Identify what objects are present in an image
    - Get the location of objects in the image
    - Generate a visualization showing detected objects with bounding boxes
    
    Args:
        image_url: URL of the image to analyze
        confidence_threshold: Minimum confidence threshold for detections
        model_name: Name of the YOLO model to use (e.g., 'yolov8n.pt', 'yolov8s.pt', etc.)
        target_objects: List of specific object classes to detect (e.g., ['person', 'car'])
        show: If True, includes visualization in the response
        
    Returns:
        JSON string containing:
        - detected_objects_image: URL of the generated image with bounding boxes
        - detections: List of detected objects with their locations and confidence scores
    """
    fig = None
    image = None
    response = None
    image_data = None
    try:
        # Load YOLO model
        model = YOLO(MODEL_NAME)
        
        # Run inference on the image
        results = model(image_url)[0]
        
        formatted_boxes = []
        
        response = requests.get(image_url)
        image_data = BytesIO(response.content)
        image = Image.open(image_data)
        fig, ax = plt.subplots(1)
        ax.imshow(image)
        
        # Process detection results
        for box in results.boxes:
            if box.conf[0] < CONFIDENCE_THRESHOLD:
                continue
                
            # Get class name
            class_id = int(box.cls[0])
            label = results.names[class_id]
            
            # Skip if not in target objects
            if TARGET_OBJECTS and label not in TARGET_OBJECTS:
                continue
                
            # Get normalized coordinates (already in 0-1 format)
            x, y, w, h = box.xywhn[0].tolist()
            
            # Get original pixel coordinates
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            
            confidence = float(box.conf[0])
            
            detection = {
                "x": float(x),
                "y": float(y),
                "width": float(w),
                "height": float(h),
                "label": label,
                "confidence": confidence,
                "original_coords": {
                    "xmin": x1,
                    "ymin": y1,
                    "xmax": x2,
                    "ymax": y2
                }
            }
            formatted_boxes.append(detection)
            
            # If show is True, add visualization elements

            label_text = f"{label}: {confidence:.2f}"
            rect = patches.Rectangle(
                (x1, y1),
                x2 - x1,
                y2 - y1,
                linewidth=2,
                edgecolor='r',
                facecolor='none'
            )
            ax.add_patch(rect)
            ax.text(
                x1,
                y1 - 5,
                label_text,
                color='red',
                fontsize=8,
                bbox=dict(facecolor='white', alpha=0.8)
            )
        
        # Always save the plot to S3
        plt.axis('off')
        
        # Save plot to bytes buffer
        # buf = BytesIO()
        # plt.savefig(buf, format='png', bbox_inches='tight', pad_inches=0)
        # buf.seek(0)
        
        # # Upload to S3
        # filename = f"yolo_detection_{str(uuid.uuid4())[:8]}.png"
        # viz_url = upload_blob_to_s3(
        #     buf.getvalue(),
        #     "llm-generated-blobs",
        #     "object_detection",
        #     filename
        # )
        # buf.close()  # Close the buffer
        # plt.close()

        print("Detections: ", formatted_boxes, "Viz URL: ", viz_url)
        
        response = {
            "image_with_detected_objects": viz_url,
            # "detections": formatted_boxes
        }
        
        return json.dumps(response, indent=2)
        
    except Exception as e:
        print("Error: ", e)
        if fig:
            plt.close(fig)  # Clean up the specific figure
        return json.dumps({
            "error": f"Error processing image with YOLO: {str(e)}"
        })
    finally:
        if fig:
            plt.close('all')  # Ensure figure is always cleaned up
        if image:
            image.close()  # Close the PIL Image object
        if image_data:
            image_data.flush()
            image_data.close()  # Close the BytesIO buffer
        if response:
            del response  # Explicitly delete the response object


# Example usage:
# show_detections("https://www.gstatic.com/aistudio/starter-apps/bounding-box/breakfast.jpg", detector="yolo", target_objects="bread")

# show_detections("https://cdn.britannica.com/10/250610-050-BC5CCDAF/Zebra-finch-Taeniopygia-guttata-bird.jpg")

# print(identify_objects_in_image("https://cdn.britannica.com/10/250610-050-BC5CCDAF/Zebra-finch-Taeniopygia-guttata-bird.jpg"))