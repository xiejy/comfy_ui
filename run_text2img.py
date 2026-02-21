"""
Generate an image via ComfyUI API using SDXL workflow.

Prerequisites:
  1. ComfyUI server running: cd ComfyUI && venv/bin/python main.py --force-fp16
  2. SDXL model downloaded to ComfyUI/models/checkpoints/
  3. pip install -r requirements.txt
"""
import json
import sys
from pathlib import Path

from api_client import run_prompt, collect_images

WORKFLOW_PATH = Path(__file__).parent / "workflows" / "text2img_sdxl.json"
OUTPUT_DIR = Path(__file__).parent / "output"


def main():
    prompt_text = (
        "A high-end beauty commercial. "
        "A luxury eyeshadow palette with matte and shimmer shades. "
        "Soft cinematic lighting, glowing skin, elegant and modern style. "
        "Ultra realistic, 4K."
    )
    if len(sys.argv) > 1:
        prompt_text = " ".join(sys.argv[1:])

    workflow = json.loads(WORKFLOW_PATH.read_text())

    # Update the positive prompt text (node "6" is the positive CLIPTextEncode)
    workflow["6"]["inputs"]["text"] = prompt_text

    print(f"Prompt: {prompt_text}")
    print("Sending to ComfyUI...")

    outputs = run_prompt(workflow)
    images = collect_images(outputs)

    OUTPUT_DIR.mkdir(exist_ok=True)
    for filename, data in images:
        out_path = OUTPUT_DIR / filename
        out_path.write_bytes(data)
        print(f"Saved: {out_path}")

    if not images:
        print("No images returned. Check ComfyUI server logs.")


if __name__ == "__main__":
    main()
