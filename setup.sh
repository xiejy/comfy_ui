#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
COMFYUI_DIR="$SCRIPT_DIR/ComfyUI"

echo "=== ComfyUI Setup for macOS (Apple Silicon) ==="

# Check for git
if ! command -v git &> /dev/null; then
    echo "Error: git is required. Install via: xcode-select --install"
    exit 1
fi

# Clone ComfyUI if not present
if [ ! -d "$COMFYUI_DIR" ]; then
    echo "Cloning ComfyUI..."
    git clone https://github.com/comfyanonymous/ComfyUI.git "$COMFYUI_DIR"
else
    echo "ComfyUI already cloned, pulling latest..."
    cd "$COMFYUI_DIR" && git pull
fi

# Create a venv with compatible Python
# ComfyUI requires Python 3.10-3.12; check if available
PYTHON_CMD=""
for v in python3.12 python3.11 python3.10; do
    if command -v "$v" &> /dev/null; then
        PYTHON_CMD="$v"
        break
    fi
done

if [ -z "$PYTHON_CMD" ]; then
    echo ""
    echo "Warning: Python 3.10-3.12 not found (you have $(python3 --version))."
    echo "ComfyUI works best with Python 3.10-3.12."
    echo "Install via: brew install python@3.12"
    echo ""
    echo "Falling back to default python3..."
    PYTHON_CMD="python3"
fi

echo "Using: $PYTHON_CMD ($($PYTHON_CMD --version 2>&1))"

VENV_DIR="$COMFYUI_DIR/venv"
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    $PYTHON_CMD -m venv "$VENV_DIR"
fi

echo "Installing ComfyUI dependencies..."
"$VENV_DIR/bin/pip" install --upgrade pip
"$VENV_DIR/bin/pip" install -r "$COMFYUI_DIR/requirements.txt"

# Install PyTorch with MPS support for Apple Silicon
echo "Installing PyTorch (MPS backend for Apple Silicon)..."
"$VENV_DIR/bin/pip" install torch torchvision torchaudio

# Download a starter model (SD 1.5 is lightweight and universally supported)
MODELS_DIR="$COMFYUI_DIR/models/checkpoints"
mkdir -p "$MODELS_DIR"

echo ""
echo "=== Setup Complete ==="
echo ""
echo "To start ComfyUI server:"
echo "  cd $COMFYUI_DIR"
echo "  venv/bin/python main.py --force-fp16"
echo ""
echo "Then open: http://127.0.0.1:8188"
echo ""
echo "To download models, place checkpoint files in:"
echo "  $MODELS_DIR"
echo ""
echo "Popular models to download:"
echo "  - SD 1.5:  https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5"
echo "  - SDXL:    https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0"
echo "  - Wan 2.1: https://huggingface.co/Wan-AI/Wan2.1-T2V-14B (text-to-video)"
echo ""
