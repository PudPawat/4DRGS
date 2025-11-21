#!/bin/bash
# Quick environment setup script for 4DRGS
# Usage: source setup_env.sh

echo "Setting up 4DRGS environment..."

# Activate conda environment
source /home/pawatchun/miniconda3/etc/profile.d/conda.sh
conda activate 4DRGS

# Set compiler flags for CUDA compatibility
export NVCC_PREPEND_FLAGS='-ccbin /usr/bin/g++-11'
export CXX=/usr/bin/g++-11

echo "✓ Environment activated"
echo "✓ Compiler flags set (GCC 11 for CUDA compatibility)"
echo ""
echo "You can now run:"
echo "  - Training: python train.py -m=output/case2_30v_10k -s=./dataset/case2 --Nviews=30 --iteration=10000 --ADC_until_iter=5000 --save_iterations 10000"
echo "  - Testing: python test.py -m=output/case2_30v_10k -s=./dataset/case2 --Nviews=30 --iteration=10000 --render_2d --render_fixview --VQR"
echo "  - Visualization: python visualize_results.py -m output/case2_30v_10k"

