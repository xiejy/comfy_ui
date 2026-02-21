"""
Generate a video via ComfyUI API using Wan 2.1 workflow.

Prerequisites:
  1. ComfyUI server running: cd ComfyUI && venv/bin/python main.py --force-fp16
  2. Wan 2.1 model downloaded to ComfyUI/models/checkpoints/
  3. pip install -r requirements.txt

Note: Wan 2.1 14B requires ~8GB+ VRAM. On macOS Apple Silicon,
      shared memory is used (requires 16GB+ unified memory recommended).
"""
import json
import sys
from pathlib import Path

from api_client import run_prompt, collect_videos

WORKFLOW_PATH = Path(__file__).parent / "workflows" / "text2video_wan21.json"
OUTPUT_DIR = Path(__file__).parent / "output"


def main():
    prompt_text = (
        "A beautiful woman walking through a sunlit garden, "
        "soft breeze moving her hair, cinematic lighting, "
        "smooth slow motion, 4K quality"
    )
    if len(sys.argv) > 1:
        prompt_text = " ".join(sys.argv[1:])

    workflow = json.loads(WORKFLOW_PATH.read_text())

    # Update the positive prompt text (node "2" is the positive CLIPTextEncode)
    workflow["2"]["inputs"]["text"] = prompt_text

    print(f"Prompt: {prompt_text}")
    print("Sending to ComfyUI...")

    outputs = run_prompt(workflow)
    videos = collect_videos(outputs)

    OUTPUT_DIR.mkdir(exist_ok=True)
    for filename, data in videos:
        out_path = OUTPUT_DIR / filename
        out_path.write_bytes(data)
        print(f"Saved: {out_path}")

    if not videos:
        print("No videos returned. Check ComfyUI server logs.")


if __name__ == "__main__":
    main()
