#!/usr/bin/env python3
"""Quick visualization of results with original images"""
import numpy as np
import SimpleITK as sitk
import matplotlib.pyplot as plt
import sys
import os

model_path = sys.argv[1] if len(sys.argv) > 1 else "output/case2_30v_10k"
dataset_path = "./dataset/case2"

# Load original DSA images
print("Loading original DSA images...")
mask_run = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(dataset_path, 'mask_run.nii.gz')))
fill_run = sitk.GetArrayFromImage(sitk.ReadImage(os.path.join(dataset_path, 'fill_run.nii.gz')))
dsa_original = np.log(mask_run + 1e-10) - np.log(fill_run + 1e-10)
dsa_original = np.clip(dsa_original, 0, dsa_original.max())

# Load rendered projections
proj_path = f"{model_path}/test/render_output/proj.nii.gz"
if os.path.exists(proj_path):
    print("Loading rendered projections...")
    img = sitk.ReadImage(proj_path)
    proj_rendered = sitk.GetArrayFromImage(img)
    
    # Compare original vs rendered
    view_idx = len(dsa_original) // 2
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    axes[0].imshow(dsa_original[view_idx], cmap='gray')
    axes[0].set_title(f"Original DSA\nView {view_idx}")
    axes[0].axis('off')
    
    axes[1].imshow(proj_rendered[view_idx], cmap='gray')
    axes[1].set_title(f"Rendered by 4DRGS\nView {view_idx}")
    axes[1].axis('off')
    
    diff = np.abs(dsa_original[view_idx] - proj_rendered[view_idx])
    axes[2].imshow(diff, cmap='hot')
    axes[2].set_title(f"Difference\nView {view_idx}")
    axes[2].axis('off')
    
    plt.suptitle("Original DSA vs Rendered Comparison", fontsize=16)
    plt.tight_layout()
    plt.savefig(f"{model_path}/original_vs_rendered.png", dpi=150, bbox_inches='tight')
    print(f"Saved comparison to {model_path}/original_vs_rendered.png")
    plt.show()

# Load volume
vol_path = f"{model_path}/test/VQR_output/vol_pred.nii.gz"
if os.path.exists(vol_path):
    print("Loading 3D volume...")
    img = sitk.ReadImage(vol_path)
    vol = sitk.GetArrayFromImage(img)
    
    # Show middle slice
    z = vol.shape[0] // 2
    plt.figure(figsize=(10, 10))
    plt.imshow(vol[z], cmap='gray')
    plt.title(f"3D Volume - Z-slice {z}/{vol.shape[0]-1}")
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(f"{model_path}/volume_preview.png", dpi=150, bbox_inches='tight')
    print(f"Saved preview to {model_path}/volume_preview.png")
    plt.show()

print("\nOriginal images are DSA (Digital Subtraction Angiography) projections")
print("computed as: DSA = log(mask_run) - log(fill_run)")
print("This highlights blood vessels by subtracting background from contrast-filled images.")

