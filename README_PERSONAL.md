# 4DRGS - Personal Setup & Usage Guide

This is a personal guide for setting up and running 4DRGS (4D Radiative Gaussian Splatting) on this system.

## Quick Start

```bash
# Activate environment
conda activate 4DRGS
export NVCC_PREPEND_FLAGS='-ccbin /usr/bin/g++-11'
export CXX=/usr/bin/g++-11

# Train model
python train.py -m=output/case2_30v_10k -s=./dataset/case2 --Nviews=30 --iteration=10000 --ADC_until_iter=5000 --save_iterations 10000

# Run inference
python test.py -m=output/case2_30v_10k -s=./dataset/case2 --Nviews=30 --iteration=10000 --render_2d --render_fixview --VQR

# Visualize results
python visualize_results.py -m output/case2_30v_10k
```

---

## Environment Setup

### Prerequisites
- CUDA 12.0+ installed
- GCC 11 available (for CUDA compilation compatibility)
- Conda installed

### Create Environment

```bash
cd /home/pawatchun/Desktop/projects/GaussianSplatting/4DGS

# Create conda environment
conda create -n 4DRGS python=3.8 -y
conda activate 4DRGS

# Install PyTorch (CUDA 12.1 compatible with CUDA 12.0)
pip install torch==2.1.2+cu121 torchvision==0.16.2+cu121 --extra-index-url https://download.pytorch.org/whl/cu121

# Install requirements
pip install -r requirements.txt

# Install ninja for faster builds
pip install ninja
```

### Install Dependencies

**Important:** Always set these environment variables when compiling CUDA extensions:
```bash
export NVCC_PREPEND_FLAGS='-ccbin /usr/bin/g++-11'
export CXX=/usr/bin/g++-11
```

#### 1. TIGRE Toolbox
```bash
git clone https://github.com/CERN/TIGRE.git
cd TIGRE
pip install .
cd ..
```

#### 2. LEAP Toolbox
```bash
git clone https://github.com/LLNL/LEAP.git
cd LEAP
sh ./etc/build.sh
cp ./build/lib/libleapct.so .
mkdir -p /home/pawatchun/.local/lib/python3.8/site-packages
python manual_install.py
cd ..
```

#### 3. tiny-cuda-nn
```bash
git clone --recursive https://github.com/nvlabs/tiny-cuda-nn
cd tiny-cuda-nn/bindings/torch
export NVCC_PREPEND_FLAGS='-ccbin /usr/bin/g++-11'
export CXX=/usr/bin/g++-11
python setup.py install
cd ../../..
```

#### 4. Submodules
```bash
# Install simple-knn
export NVCC_PREPEND_FLAGS='-ccbin /usr/bin/g++-11'
export CXX=/usr/bin/g++-11
pip install submodules/simple-knn

# Install diff-Xray-gaussian-rasterization-voxelization
pip install submodules/diff-Xray-gaussian-rasterization-voxelization
```

### Verify Installation
```bash
conda activate 4DRGS
python -c "import torch; import tinycudann; import diff_Xray_gaussian_rasterization_voxelization; import simple_knn; from leapctype import *; from leaptorch import Projector; print('All imports successful!')"
```

---

## Dataset Setup

### Download Dataset
The case2 dataset is already downloaded at: `./dataset/case2/`

If you need to download it again:
```bash
pip install gdown
cd dataset
gdown --folder https://drive.google.com/drive/folders/1vNnNfgAFzntEOZIhjm3PRMGh-1Vf2GeR -O case2
cd case2
# Fix nested directory if needed
if [ -d "case2" ]; then mv case2/* . && rmdir case2; fi
```

### Dataset Structure
```
dataset/case2/
├── fill_run.nii.gz      # X-ray with contrast agent
├── mask_run.nii.gz      # X-ray without contrast agent
├── DSA.nii.gz          # Computed DSA images (log(mask) - log(fill))
├── vol_ref.nii.gz      # Reference 3D volume (ground truth)
├── mesh_ref.obj        # Reference 3D mesh (ground truth)
└── transforms.json     # Camera parameters and geometry
```

**Original Images:** The original images are DSA (Digital Subtraction Angiography) projections computed as:
```
DSA = log(mask_run) - log(fill_run)
```
This highlights blood vessels by subtracting background from contrast-filled images.

---

## Training

### Quick Training (10k iterations, ~4 minutes)
```bash
conda activate 4DRGS
export NVCC_PREPEND_FLAGS='-ccbin /usr/bin/g++-11'
export CXX=/usr/bin/g++-11

python train.py -m=output/case2_30v_10k -s=./dataset/case2 \
    --Nviews=30 \
    --iteration=10000 \
    --ADC_until_iter=5000 \
    --save_iterations 10000
```

### Full Training (30k iterations, ~tens of minutes)
```bash
python train.py -m=output/case2_30v_30k -s=./dataset/case2 \
    --Nviews=30 \
    --iteration=30000 \
    --ADC_until_iter=15000 \
    --save_iterations 30000
```

**Important:** Always specify `--save_iterations` to match your `--iteration` value, otherwise the model won't be saved!

### Training Output
- Model checkpoints: `output/{model_name}/point_cloud/iteration_{N}/`
- Training metrics: `output/{model_name}/train/render_output/logs.txt`
- TensorBoard logs: `output/{model_name}/events.out.tfevents.*`

---

## Inference/Testing

### Run All Tests
```bash
conda activate 4DRGS
export NVCC_PREPEND_FLAGS='-ccbin /usr/bin/g++-11'
export CXX=/usr/bin/g++-11

python test.py -m=output/case2_30v_10k -s=./dataset/case2 \
    --Nviews=30 \
    --iteration=10000 \
    --render_2d \
    --render_fixview \
    --VQR
```

### Test Options
- `--render_2d`: Multi-view 2D rendering (computes PSNR/SSIM)
- `--render_fixview`: Fixed-viewpoint temporal rendering
- `--VQR`: 3D volume reconstruction and mesh extraction (computes CD/HD95)

### Test Outputs
```
output/{model_name}/test/
├── render_output/
│   ├── proj.nii.gz          # Rendered projections (all views)
│   └── logs.txt             # PSNR/SSIM metrics
├── fixview_render/
│   └── viewpoint_0/
│       └── proj.nii.gz      # Temporal sequence from fixed view
└── VQR_output/
    ├── vol_pred.nii.gz      # Reconstructed 3D volume
    ├── mesh_pred.obj        # Extracted mesh
    ├── mesh_pred_align.obj   # Aligned mesh (for comparison)
    └── logs.txt             # CD/HD95 metrics
```

---

## Visualization

### Python Visualization Scripts

#### 1. Full Visualization
```bash
conda activate 4DRGS
python visualize_results.py -m output/case2_30v_10k
```

Options:
- `--show_projections`: Show rendered projections
- `--show_volume`: Show 3D volume slices
- `--show_mesh`: Show 3D mesh (interactive)
- `--show_fixview`: Show fixed-view temporal rendering
- `--compare`: Compare with reference volume
- `--save_figs DIR`: Save figures to directory

#### 2. Original Images
```bash
python visualize_original.py -s ./dataset/case2
python visualize_original.py -s ./dataset/case2 -m output/case2_30v_10k  # Compare
```

#### 3. Quick View
```bash
python quick_view.py output/case2_30v_10k
```

### Medical Imaging Software

For advanced visualization of NII files:

**ITK-SNAP:**
```bash
sudo apt-get install itksnap
itksnap output/case2_30v_10k/test/VQR_output/vol_pred.nii.gz
```

**3D Slicer:**
- Download from: https://www.slicer.org/
- Open NII files for 3D rendering and analysis

### Mesh Visualization
```bash
python -c "import open3d as o3d; mesh = o3d.io.read_triangle_mesh('output/case2_30v_10k/test/VQR_output/mesh_pred_align.obj'); o3d.visualization.draw_geometries([mesh])"
```

---

## Important Notes

### GCC Compatibility Issue
This system uses GCC 13.3.0, which has compatibility issues with PyTorch's bundled pybind11. **Always** set these environment variables when compiling CUDA extensions:

```bash
export NVCC_PREPEND_FLAGS='-ccbin /usr/bin/g++-11'
export CXX=/usr/bin/g++-11
```

Add to your `~/.bashrc` or create an alias:
```bash
alias activate_4drgs='conda activate 4DRGS && export NVCC_PREPEND_FLAGS="-ccbin /usr/bin/g++-11" && export CXX="/usr/bin/g++-11"'
```

### CUDA Version
- System CUDA: 12.0
- PyTorch CUDA: 12.1 (compatible)
- If you get CUDA mismatch errors, reinstall PyTorch with matching CUDA version

### Model Checkpoints
- Checkpoints are saved at: `output/{model_name}/point_cloud/iteration_{N}/`
- Always specify `--save_iterations` when training
- Use `--iteration -1` in test.py to load latest checkpoint automatically

---

## File Locations Reference

### Input Data
- Dataset: `./dataset/case2/`
- Original DSA images: `./dataset/case2/DSA.nii.gz`
- Reference volume: `./dataset/case2/vol_ref.nii.gz`
- Reference mesh: `./dataset/case2/mesh_ref.obj`

### Model Outputs
- Training: `output/{model_name}/train/`
- Testing: `output/{model_name}/test/`
- Checkpoints: `output/{model_name}/point_cloud/iteration_{N}/`

### Visualization Scripts
- `visualize_results.py` - Full visualization suite
- `visualize_original.py` - Original DSA images
- `quick_view.py` - Quick preview

---

## Troubleshooting

### Import Errors
```bash
# Check if all modules are installed
conda activate 4DRGS
python -c "import torch; import tinycudann; import diff_Xray_gaussian_rasterization_voxelization; import simple_knn; from leapctype import *; print('OK')"
```

### CUDA Compilation Errors
- Make sure `NVCC_PREPEND_FLAGS` and `CXX` are set
- Check GCC 11 is available: `which g++-11`
- Reinstall submodules with correct compiler flags

### Missing Checkpoints
- Check if `--save_iterations` was specified during training
- Verify checkpoint exists: `ls output/{model_name}/point_cloud/iteration_*/`

### Dataset Not Found
- Verify dataset path: `ls dataset/case2/`
- Re-download if needed using gdown command above

---

## Example Workflow

```bash
# 1. Activate environment
conda activate 4DRGS
export NVCC_PREPEND_FLAGS='-ccbin /usr/bin/g++-11'
export CXX=/usr/bin/g++-11

# 2. Train model
python train.py -m=output/case2_30v_10k -s=./dataset/case2 \
    --Nviews=30 --iteration=10000 --ADC_until_iter=5000 --save_iterations 10000

# 3. Run inference
python test.py -m=output/case2_30v_10k -s=./dataset/case2 \
    --Nviews=30 --iteration=10000 --render_2d --render_fixview --VQR

# 4. Visualize
python visualize_results.py -m output/case2_30v_10k --show_volume --show_mesh
python visualize_original.py -s ./dataset/case2 -m output/case2_30v_10k
```

---

## Metrics Interpretation

### 2D Rendering Metrics
- **PSNR** (Peak Signal-to-Noise Ratio): Higher is better (dB)
  - Train: ~38 dB, Eval: ~36 dB (good quality)
- **SSIM** (Structural Similarity Index): Range 0-1, higher is better
  - Train: ~0.92, Eval: ~0.90 (excellent)

### 3D Reconstruction Metrics
- **CD** (Chamfer Distance): Lower is better (mm)
  - ~1.5 mm (good accuracy)
- **HD95** (95th percentile Hausdorff Distance): Lower is better (mm)
  - ~2.4 mm (good surface accuracy)

---

## Useful Commands

```bash
# Check training progress
tail -f output/case2_30v_10k/time.txt

# View metrics
cat output/case2_30v_10k/test/render_output/logs.txt
cat output/case2_30v_10k/test/VQR_output/logs.txt

# Check GPU usage
nvidia-smi

# List all checkpoints
find output/case2_30v_10k -name "point_cloud.ply" -type f
```

---

## References

- Original Repository: https://github.com/ShanghaiTech-IMPACT/4DRGS
- Paper: https://arxiv.org/abs/2412.12919
- Project Page: https://shanghaitech-impact.github.io/4DRGS/

---

**Last Updated:** 2024-11-21
**System:** Linux, CUDA 12.0, GCC 13.3.0 (using g++-11 for compilation)

