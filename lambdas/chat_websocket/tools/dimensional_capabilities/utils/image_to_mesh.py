import os
from gradio_client import Client, file
from tools.dimensional_capabilities.utils.glb_to_point_cloud import glb_to_pointcloud
import uuid
from s3_utils import upload_blob_to_s3

BUCKET_NAME = "llm-generated-blobs"

class ImageTo3DMesh:
    def __init__(self):
        """Initialize the client and create necessary directories"""
        self.client = Client("TencentARC/InstantMesh", hf_token=os.getenv("HUGGING_FACE_TOKEN"))
        self.output_dir = "output"
        os.makedirs(self.output_dir, exist_ok=True)

    def check_input_image(self, image_path):
        """Step 1: Validate the input image"""
        try:
            result = self.client.predict(
                input_image=file(image_path),
                api_name="/check_input_image"
            )
            print("Input image check passed", result)
            return True
        except Exception as e:
            print(f"Error checking input image: {e}")
            return False

    def preprocess_image(self, image_path, remove_background=True):
        """Step 2: Preprocess the input image"""
        try:
            result = self.client.predict(
                input_image=file(image_path),
                do_remove_background=remove_background,
                api_name="/preprocess"
            )
            print("Image preprocessing completed")
            return result
        except Exception as e:
            print(f"Error preprocessing image: {e}")
            return None

    def generate_multiviews(self, processed_image_path, sample_steps=75, sample_seed=42):
        """Step 3: Generate multiple views from the processed image"""
        print("Generating multi-views")
        try:
            result = self.client.predict(
                input_image=file(processed_image_path),
                sample_steps=sample_steps,
                sample_seed=sample_seed,
                api_name="/generate_mvs"
            )
            print("Multi-view generation completed", result)
            return result
        except Exception as e:
            print(f"Error generating multi-views: {e}")
            return None

    def generate_3d_mesh(self):
        """Step 4: Generate the final 3D mesh"""
        try:
            obj_path, glb_path = self.client.predict(
                api_name="/make3d"
            )
            print("3D mesh generation completed", obj_path, glb_path)
            return obj_path, glb_path
        except Exception as e:
            print(f"Error generating 3D mesh: {e}")
            return None, None

    def generate_point_cloud(self, glb_path, output_path, num_points=500000):
        """Step 5: Generate point cloud from GLB file"""
        try:
            glb_to_pointcloud(glb_path, output_path, num_points)
            print(f"Point cloud generation completed: {output_path}")
            return output_path
        except Exception as e:
            print(f"Error generating point cloud: {e}")
            return None

def create_3d_model(image_path, remove_background=True, sample_steps=75, sample_seed=42, generate_pointcloud=True):
    """Main function to convert image to 3D model and optionally generate point cloud"""
    converter = ImageTo3DMesh()
    
    # Step 1: Check input image
    if not converter.check_input_image(image_path):
        raise ValueError("Invalid input image")
    
    # Step 2: Preprocess image
    processed_image = converter.preprocess_image(image_path, remove_background)
    if processed_image is None:
        raise ValueError("Image preprocessing failed")
    
    # Step 3: Generate multiple views
    multiview_result = converter.generate_multiviews(processed_image, sample_steps, sample_seed)
    if multiview_result is None:
        raise ValueError("Multi-view generation failed")
    
    # Step 4: Generate 3D mesh
    obj_path, glb_path = converter.generate_3d_mesh()
    if obj_path is None or glb_path is None:
        raise ValueError("3D mesh generation failed")
    
    # Upload files to S3
    try:
        with open(glb_path, 'rb') as glb_file:
            glb_data = glb_file.read()
            glb_filename = f"model_{uuid.uuid4()}.glb"
            glb_url = upload_blob_to_s3(glb_data, BUCKET_NAME, "3d_models", glb_filename)
    except Exception as e:
        raise ValueError(f"Failed to upload 3D files to S3: {str(e)}")
    
    results = {
        'glb_url': glb_url
    }
    
    # Step 5: Generate point cloud if requested
    if generate_pointcloud:
        ply_output = os.path.join(os.path.dirname(glb_path), 'pointcloud.ply')
        pointcloud_path = converter.generate_point_cloud(glb_path, ply_output)
        
        if pointcloud_path:
            try:
                with open(pointcloud_path, 'rb') as ply_file:
                    ply_data = ply_file.read()
                    ply_filename = f"pointcloud_{uuid.uuid4()}.ply"
                    ply_url = upload_blob_to_s3(ply_data, BUCKET_NAME, "3d_models", ply_filename)
                    results['pointcloud_url'] = ply_url
            except Exception as e:
                print(f"Failed to upload point cloud to S3: {str(e)}")
    
    # Clean up local files
    try:
        os.remove(obj_path)
        os.remove(glb_path)
        if generate_pointcloud and pointcloud_path:
            os.remove(pointcloud_path)
    except Exception as e:
        print(f"Warning: Failed to clean up some local files: {str(e)}")
    
    return results

# Remove everything below this point (Gradio interface code) 