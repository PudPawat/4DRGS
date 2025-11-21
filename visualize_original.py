#!/usr/bin/env python3
"""
Visualize original DSA images from the dataset
"""

import os
import sys
import numpy as np
import SimpleITK as sitk
import matplotlib.pyplot as plt
import argparse

def load_dsa_images(datapath):
    """Load and compute DSA images from fill_run and mask_run"""
    mask_run_file = os.path.join(datapath, 'mask_run.nii.gz')
    fill_run_file = os.path.join(datapath, 'fill_run.nii.gz')
    dsa_file = os.path.join(datapath, 'DSA.nii.gz')
    
    print(f"Loading mask_run: {mask_run_file}")
    mask_run = sitk.GetArrayFromImage(sitk.ReadImage(mask_run_file))
    
    print(f"Loading fill_run: {fill_run_file}")
    fill_run = sitk.GetArrayFromImage(sitk.ReadImage(fill_run_file))
    
    # Compute DSA: log(mask) - log(fill)
    # This is the standard DSA processing to highlight vessels
    print("Computing DSA images (log(mask) - log(fill))...")
    proj = np.log(mask_run + 1e-10) - np.log(fill_run + 1e-10)
    proj = np.clip(proj, 0, proj.max())
    
    # Save if DSA file doesn't exist
    if not os.path.exists(dsa_file):
        print(f"Saving DSA images to: {dsa_file}")
        sitk.WriteImage(sitk.GetImageFromArray(proj), dsa_file)
    else:
        print(f"Loading existing DSA file: {dsa_file}")
        proj = sitk.GetArrayFromImage(sitk.ReadImage(dsa_file))
    
    return proj, mask_run, fill_run

def visualize_original_images(datapath, save_dir=None):
    """Visualize original DSA images"""
    proj, mask_run, fill_run = load_dsa_images(datapath)
    
    print(f"\nDSA Projections shape: {proj.shape}")
    print(f"Mask run shape: {mask_run.shape}")
    print(f"Fill run shape: {fill_run.shape}")
    
    n_views = proj.shape[0]
    
    # Show first, middle, and last DSA projections
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    
    views_to_show = [0, n_views//2, n_views-1]
    
    # Top row: DSA projections (original images)
    for idx, view_idx in enumerate(views_to_show):
        axes[0, idx].imshow(proj[view_idx], cmap='gray')
        axes[0, idx].set_title(f'DSA Projection - View {view_idx}/{n_views-1}\n(Original Image)')
        axes[0, idx].axis('off')
    
    # Bottom row: Comparison - Fill run (with contrast)
    for idx, view_idx in enumerate(views_to_show):
        axes[1, idx].imshow(fill_run[view_idx], cmap='gray')
        axes[1, idx].set_title(f'Fill Run (with contrast) - View {view_idx}')
        axes[1, idx].axis('off')
    
    plt.suptitle('Original DSA Images (Digital Subtraction Angiography)', fontsize=16, y=0.98)
    plt.tight_layout()
    
    if save_dir:
        os.makedirs(save_dir, exist_ok=True)
        plt.savefig(os.path.join(save_dir, 'original_dsa_images.png'), dpi=150, bbox_inches='tight')
        print(f"\nSaved to: {os.path.join(save_dir, 'original_dsa_images.png')}")
    
    plt.show()
    
    # Show comparison: DSA vs Mask vs Fill
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    view_idx = n_views // 2
    
    axes[0].imshow(mask_run[view_idx], cmap='gray')
    axes[0].set_title(f'Mask Run (without contrast)\nView {view_idx}')
    axes[0].axis('off')
    
    axes[1].imshow(fill_run[view_idx], cmap='gray')
    axes[1].set_title(f'Fill Run (with contrast)\nView {view_idx}')
    axes[1].axis('off')
    
    axes[2].imshow(proj[view_idx], cmap='gray')
    axes[2].set_title(f'DSA (log(mask) - log(fill))\nView {view_idx} - Original Image')
    axes[2].axis('off')
    
    plt.suptitle('DSA Image Formation Process', fontsize=16)
    plt.tight_layout()
    
    if save_dir:
        plt.savefig(os.path.join(save_dir, 'dsa_formation.png'), dpi=150, bbox_inches='tight')
        print(f"Saved to: {os.path.join(save_dir, 'dsa_formation.png')}")
    
    plt.show()
    
    return proj

def compare_with_rendered(datapath, model_path, view_idx=None):
    """Compare original DSA images with rendered projections"""
    proj_original, _, _ = load_dsa_images(datapath)
    
    # Load rendered projections
    rendered_path = os.path.join(model_path, "test", "render_output", "proj.nii.gz")
    if not os.path.exists(rendered_path):
        print(f"Rendered projections not found: {rendered_path}")
        return
    
    proj_rendered = sitk.GetArrayFromImage(sitk.ReadImage(rendered_path))
    
    if view_idx is None:
        view_idx = len(proj_original) // 2
    
    print(f"\nComparing view {view_idx}")
    print(f"Original shape: {proj_original.shape}")
    print(f"Rendered shape: {proj_rendered.shape}")
    
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    axes[0].imshow(proj_original[view_idx], cmap='gray')
    axes[0].set_title(f'Original DSA\nView {view_idx}')
    axes[0].axis('off')
    
    axes[1].imshow(proj_rendered[view_idx], cmap='gray')
    axes[1].set_title(f'Rendered by 4DRGS\nView {view_idx}')
    axes[1].axis('off')
    
    # Difference
    diff = np.abs(proj_original[view_idx] - proj_rendered[view_idx])
    axes[2].imshow(diff, cmap='hot')
    axes[2].set_title(f'Absolute Difference\nView {view_idx}')
    axes[2].axis('off')
    
    plt.suptitle('Original vs Rendered Comparison', fontsize=16)
    plt.tight_layout()
    plt.show()

def main():
    parser = argparse.ArgumentParser(description="Visualize original DSA images")
    parser.add_argument("-s", "--source_path", type=str, 
                       default="./dataset/case2",
                       help="Path to dataset directory")
    parser.add_argument("-m", "--model_path", type=str, default=None,
                       help="Path to model output (for comparison)")
    parser.add_argument("--view", type=int, default=None,
                       help="Specific view index to show")
    parser.add_argument("--save_dir", type=str, default=None,
                       help="Directory to save figures")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.source_path):
        print(f"Error: Dataset path not found: {args.source_path}")
        return
    
    print("=" * 60)
    print("Visualizing Original DSA Images")
    print("=" * 60)
    print("\nDSA (Digital Subtraction Angiography) images are computed as:")
    print("  DSA = log(mask_run) - log(fill_run)")
    print("\nWhere:")
    print("  - mask_run: X-ray images WITHOUT contrast agent")
    print("  - fill_run: X-ray images WITH contrast agent")
    print("  - DSA: Highlights blood vessels by subtracting background")
    print("=" * 60)
    
    proj = visualize_original_images(args.source_path, args.save_dir)
    
    if args.model_path:
        compare_with_rendered(args.source_path, args.model_path, args.view)

if __name__ == "__main__":
    main()

