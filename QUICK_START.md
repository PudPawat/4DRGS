# 4DRGS Quick Start

## One-Time Setup (Already Done ✓)
Everything is already installed! Just activate the environment.

## Daily Usage

### 1. Activate Environment
```bash
cd /home/pawatchun/Desktop/projects/GaussianSplatting/4DGS
source setup_env.sh
```

Or manually:
```bash
conda activate 4DRGS
export NVCC_PREPEND_FLAGS='-ccbin /usr/bin/g++-11'
export CXX=/usr/bin/g++-11
```

### 2. Train Model
```bash
python train.py -m=output/case2_30v_10k -s=./dataset/case2 \
    --Nviews=30 --iteration=10000 --ADC_until_iter=5000 --save_iterations 10000
```

### 3. Run Inference
```bash
python test.py -m=output/case2_30v_10k -s=./dataset/case2 \
    --Nviews=30 --iteration=10000 --render_2d --render_fixview --VQR
```

### 4. Visualize
```bash
# Full visualization
python visualize_results.py -m output/case2_30v_10k

# Original images
python visualize_original.py -s ./dataset/case2

# Quick preview
python quick_view.py output/case2_30v_10k
```

## Important Reminders

⚠️ **Always set compiler flags** when running training/inference:
```bash
export NVCC_PREPEND_FLAGS='-ccbin /usr/bin/g++-11'
export CXX=/usr/bin/g++-11
```

⚠️ **Always specify `--save_iterations`** when training (must match `--iteration`)

## Output Locations

- **Model checkpoints:** `output/{model_name}/point_cloud/iteration_{N}/`
- **Test results:** `output/{model_name}/test/`
- **Metrics:** Check `logs.txt` files in output directories

## See README_PERSONAL.md for full documentation

