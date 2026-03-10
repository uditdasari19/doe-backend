import trimesh
import numpy as np
import argparse
import os

def glb_to_pointcloud(input_path, output_path, num_points=10000):
    """
    Convert GLB file to point cloud and save as PLY/NPY file, retaining colors.
    
    Args:
        input_path (str): Path to input GLB file
        output_path (str): Path to output point cloud file
        num_points (int): Number of points to sample from the mesh
    """
    # Load the GLB file
    scene = trimesh.load(input_path)
    
    # If it's a scene, extract the mesh and colors
    if isinstance(scene, trimesh.Scene):
        # Initialize lists to store vertices, faces and colors
        vertices = []
        faces = []
        colors = []
        face_offset = 0
        
        # Process each mesh in the scene
        for geometry in scene.geometry.values():
            # Add vertices and faces
            vertices.append(geometry.vertices)
            faces.append(geometry.faces + face_offset)
            face_offset += len(geometry.vertices)
            
            # Get vertex colors
            if hasattr(geometry.visual, 'vertex_colors'):
                colors.append(geometry.visual.vertex_colors)
            elif hasattr(geometry.visual, 'face_colors'):
                # Repeat face colors for each vertex in the face
                face_colors = geometry.visual.face_colors
                vertex_colors = np.repeat(face_colors, 3, axis=0)
                colors.append(vertex_colors[:len(geometry.vertices)])
            else:
                # If no colors found, use white as default
                colors.append(np.full((len(geometry.vertices), 4), [255, 255, 255, 255], dtype=np.uint8))
        
        # Combine all meshes
        vertices = np.vstack(vertices)
        faces = np.vstack(faces)
        colors = np.vstack(colors)
        
        mesh = trimesh.Trimesh(vertices=vertices, faces=faces, vertex_colors=colors)
    else:
        mesh = scene
        if not hasattr(mesh.visual, 'vertex_colors'):
            # If no colors found, use white as default
            mesh.visual.vertex_colors = np.full((len(mesh.vertices), 4), [255, 255, 255, 255], dtype=np.uint8)
    
    # Sample points and their colors from the mesh surface
    points, face_indices = trimesh.sample.sample_surface(mesh, num_points)
    
    # Get colors for sampled points
    if hasattr(mesh.visual, 'vertex_colors'):
        # Interpolate colors from vertices
        faces = mesh.faces[face_indices]
        vertices = mesh.vertices[faces]
        vertex_colors = mesh.visual.vertex_colors[faces]
        
        # Calculate barycentric coordinates
        barycentric = trimesh.triangles.points_to_barycentric(vertices, points)
        
        # Interpolate colors using barycentric coordinates
        # Reshape barycentric coordinates to match vertex_colors shape
        barycentric = barycentric.reshape(-1, 3, 1)
        # Multiply and sum along the correct axis
        colors = np.sum(vertex_colors * barycentric, axis=1)
        colors = colors.astype(np.uint8)
    else:
        colors = np.full((num_points, 4), [255, 255, 255, 255], dtype=np.uint8)
    
    # Get file extension
    _, ext = os.path.splitext(output_path)
    
    # Save the point cloud
    if ext.lower() == '.ply':
        # Create a PointCloud object with colors
        cloud = trimesh.PointCloud(vertices=points, colors=colors)
        # Save as PLY
        cloud.export(output_path)
    elif ext.lower() == '.npy':
        # Save as NumPy array with colors
        np.save(output_path, {'points': points, 'colors': colors})
    else:
        raise ValueError("Output format must be either .ply or .npy")
    
    print(f"Converted {input_path} to colored point cloud with {num_points} points")
    print(f"Saved to {output_path}")

def main():
    parser = argparse.ArgumentParser(description="Convert GLB file to colored point cloud")
    parser.add_argument("input_path", help="Path to input GLB file")
    parser.add_argument("output_path", help="Path to output point cloud file (.ply or .npy)")
    parser.add_argument("--num_points", type=int, default=500000, 
                        help="Number of points to sample (default: 1000000)")
    
    args = parser.parse_args()
    
    glb_to_pointcloud(args.input_path, args.output_path, args.num_points)

if __name__ == "__main__":
    main() 