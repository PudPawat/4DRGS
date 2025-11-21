#!/usr/bin/env python3
"""
Visualization script for 4DRGS results
Displays projections, 3D volumes, and meshes
"""

import os
import sys
import numpy as np
import SimpleITK as sitk
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import argparse

try:
    import open3d as o3d
    HAS_OPEN3D = True
except ImportError:
    HAS_OPEN3D = False
    print("Warning: open3d not available. Mesh visualization will be limited.")

def load_nii(filepath):
    """Load NII file and return numpy array"""
    if not os.path.exists(filepath):
        print(f"Error: File not found: {filepath}")
        return None
    img = sitk.ReadImage(filepath)
    arr = sitk.GetArrayFromImage(img)
    return arr, img

def visualize_projections(proj_path, title="Projections"):
    """Visualize projection images"""
    arr, img = load_nii(proj_path)
    if arr is None:
        return
    
    print(f"Projection shape: {arr.shape}")
    n_views = arr.shape[0]
    
    # Show first, middle, and last views
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    views_to_show = [0, n_views//2, n_views-1]
    
    for idx, view_idx in enumerate(views_to_show):
        axes[idx].imshow(arr[view_idx], cmap='gray')
        axes[idx].set_title(f'{title} - View {view_idx}/{n_views-1}')
        axes[idx].axis('off')
    
    plt.tight_layout()
    return fig

def visualize_volume_slices(vol_path, title="3D Volume"):
    """Visualize 3D volume as slices"""
    arr, img = load_nii(vol_path)
    if arr is None:
        return
    
    print(f"Volume shape: {arr.shape}")
    print(f"Spacing: {img.GetSpacing()}")
    
    # Get middle slices in each dimension
    z_slice = arr.shape[0] // 2
    y_slice = arr.shape[1] // 2
    x_slice = arr.shape[2] // 2
    
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    
    # Z-slice (axial)
    axes[0].imshow(arr[z_slice, :, :], cmap='gray')
    axes[0].set_title(f'{title} - Z-slice {z_slice}')
    axes[0].axis('off')
    
    # Y-slice (coronal)
    axes[1].imshow(arr[:, y_slice, :], cmap='gray')
    axes[1].set_title(f'{title} - Y-slice {y_slice}')
    axes[1].axis('off')
    
    # X-slice (sagittal)
    axes[2].imshow(arr[:, :, x_slice], cmap='gray')
    axes[2].set_title(f'{title} - X-slice {x_slice}')
    axes[2].axis('off')
    
    plt.tight_layout()
    return fig

def visualize_mesh(mesh_path, title="3D Mesh"):
    """Visualize 3D mesh"""
    if not os.path.exists(mesh_path):
        print(f"Error: Mesh file not found: {mesh_path}")
        return None
    
    if not HAS_OPEN3D:
        print("open3d not available. Install with: pip install open3d")
        return None
    
    mesh = o3d.io.read_triangle_mesh(mesh_path)
    if len(mesh.vertices) == 0:
        print(f"Error: Empty mesh in {mesh_path}")
        return None
    
    print(f"Mesh vertices: {len(mesh.vertices)}, triangles: {len(mesh.triangles)}")
    
    # Compute normals for better visualization
    mesh.compute_vertex_normals()
    
    # Create visualization
    vis = o3d.visualization.Visualizer()
    vis.create_window(window_name=title, width=800, height=600)
    vis.add_geometry(mesh)
    
    # Set up camera
    ctr = vis.get_view_control()
    ctr.set_zoom(0.7)
    
    vis.run()
    vis.destroy_window()
    
    return mesh

def visualize_comparison(pred_path, ref_path=None, title="Comparison"):
    """Compare predicted and reference volumes"""
    pred_arr, pred_img = load_nii(pred_path)
    if pred_arr is None:
        return
    
    if ref_path and os.path.exists(ref_path):
        ref_arr, ref_img = load_nii(ref_path)
        if ref_arr is not None:
            # Show side-by-side comparison
            z_slice = pred_arr.shape[0] // 2
            fig, axes = plt.subplots(1, 2, figsize=(12, 6))
            
            axes[0].imshow(pred_arr[z_slice], cmap='gray')
            axes[0].set_title(f'Predicted - Z-slice {z_slice}')
            axes[0].axis('off')
            
            axes[1].imshow(ref_arr[z_slice], cmap='gray')
            axes[1].set_title(f'Reference - Z-slice {z_slice}')
            axes[1].axis('off')
            
            plt.tight_layout()
            return fig
    
    # Just show prediction
    return visualize_volume_slices(pred_path, title)

def main():
    parser = argparse.ArgumentParser(description="Visualize 4DRGS results")
    parser.add_argument("-m", "--model_path", type=str, required=True,
                       help="Path to model output directory")
    parser.add_argument("--show_projections", action="store_true",
                       help="Show projection images")
    parser.add_argument("--show_volume", action="store_true",
                       help="Show 3D volume slices")
    parser.add_argument("--show_mesh", action="store_true",
                       help="Show 3D mesh")
    parser.add_argument("--show_fixview", action="store_true",
                       help="Show fixed-view temporal rendering")
    parser.add_argument("--compare", action="store_true",
                       help="Compare with reference")
    parser.add_argument("--save_figs", type=str, default=None,
                       help="Directory to save figures (optional)")
    
    args = parser.parse_args()
    
    model_path = args.model_path
    test_path = os.path.join(model_path, "test")
    
    if not os.path.exists(test_path):
        print(f"Error: Test output directory not found: {test_path}")
        return
    
    # Show all if none specified
    show_all = not any([args.show_projections, args.show_volume, 
                        args.show_mesh, args.show_fixview])
    
    if args.show_projections or show_all:
        proj_path = os.path.join(test_path, "render_output", "proj.nii.gz")
        if os.path.exists(proj_path):
            print("\n=== Visualizing Projections ===")
            fig = visualize_projections(proj_path, "Rendered Projections")
            if args.save_figs:
                os.makedirs(args.save_figs, exist_ok=True)
                fig.savefig(os.path.join(args.save_figs, "projections.png"), dpi=150)
            plt.show()
        else:
            print(f"Projections not found: {proj_path}")
    
    if args.show_fixview or show_all:
        fixview_path = os.path.join(test_path, "fixview_render", "viewpoint_0", "proj.nii.gz")
        if os.path.exists(fixview_path):
            print("\n=== Visualizing Fixed-View Temporal Rendering ===")
            fig = visualize_projections(fixview_path, "Fixed-View Temporal")
            if args.save_figs:
                os.makedirs(args.save_figs, exist_ok=True)
                fig.savefig(os.path.join(args.save_figs, "fixview_temporal.png"), dpi=150)
            plt.show()
        else:
            print(f"Fixed-view rendering not found: {fixview_path}")
    
    if args.show_volume or show_all:
        vol_path = os.path.join(test_path, "VQR_output", "vol_pred.nii.gz")
        if os.path.exists(vol_path):
            print("\n=== Visualizing 3D Volume ===")
            if args.compare:
                ref_path = os.path.join(model_path.replace("output", "dataset"), "vol_ref.nii.gz")
                fig = visualize_comparison(vol_path, ref_path, "Volume Comparison")
            else:
                fig = visualize_volume_slices(vol_path, "Reconstructed Volume")
            if args.save_figs and fig:
                os.makedirs(args.save_figs, exist_ok=True)
                fig.savefig(os.path.join(args.save_figs, "volume_slices.png"), dpi=150)
            if fig:
                plt.show()
        else:
            print(f"Volume not found: {vol_path}")
    
    if args.show_mesh or show_all:
        mesh_path = os.path.join(test_path, "VQR_output", "mesh_pred_align.obj")
        if os.path.exists(mesh_path):
            print("\n=== Visualizing 3D Mesh ===")
            print("Opening 3D mesh viewer. Close the window to continue.")
            visualize_mesh(mesh_path, "Reconstructed 3D Vessel Mesh")
        else:
            print(f"Mesh not found: {mesh_path}")
    
    # Print metrics if available
    logs_path = os.path.join(test_path, "render_output", "logs.txt")
    if os.path.exists(logs_path):
        print("\n=== Metrics ===")
        with open(logs_path, 'r') as f:
            print(f.read())
    
    logs_path = os.path.join(test_path, "VQR_output", "logs.txt")
    if os.path.exists(logs_path):
        print("\n=== 3D Reconstruction Metrics ===")
        with open(logs_path, 'r') as f:
            print(f.read())

if __name__ == "__main__":
    main()

