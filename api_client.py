import json
import uuid
import urllib.request
import urllib.parse
from io import BytesIO
from PIL import Image
import websocket


COMFYUI_URL = "127.0.0.1:8188"


def queue_prompt(prompt, client_id=None):
    """Queue a workflow prompt for execution."""
    if client_id is None:
        client_id = str(uuid.uuid4())
    payload = {"prompt": prompt, "client_id": client_id}
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"http://{COMFYUI_URL}/prompt",
        data=data,
        headers={"Content-Type": "application/json"},
    )
    resp = json.loads(urllib.request.urlopen(req).read())
    return resp["prompt_id"], client_id


def get_history(prompt_id):
    """Get execution history for a given prompt."""
    url = f"http://{COMFYUI_URL}/history/{prompt_id}"
    resp = json.loads(urllib.request.urlopen(url).read())
    return resp.get(prompt_id, {})


def get_image(filename, subfolder="", folder_type="output"):
    """Download a generated image from ComfyUI server."""
    params = urllib.parse.urlencode(
        {"filename": filename, "subfolder": subfolder, "type": folder_type}
    )
    url = f"http://{COMFYUI_URL}/view?{params}"
    with urllib.request.urlopen(url) as resp:
        return resp.read()


def wait_for_completion(prompt_id, client_id):
    """Wait for a queued prompt to finish via WebSocket."""
    ws = websocket.WebSocket()
    ws.connect(f"ws://{COMFYUI_URL}/ws?clientId={client_id}")
    try:
        while True:
            msg = ws.recv()
            if isinstance(msg, str):
                data = json.loads(msg)
                if data["type"] == "executing":
                    node = data["data"].get("node")
                    if node is None and data["data"].get("prompt_id") == prompt_id:
                        return
    finally:
        ws.close()


def run_prompt(prompt):
    """Queue a prompt, wait for it to complete, and return output metadata."""
    prompt_id, client_id = queue_prompt(prompt)
    print(f"Queued prompt: {prompt_id}")
    wait_for_completion(prompt_id, client_id)
    print("Generation complete.")
    history = get_history(prompt_id)
    return history.get("outputs", {})


def collect_images(outputs):
    """Extract all generated images from prompt outputs."""
    images = []
    for node_id, node_output in outputs.items():
        for img_info in node_output.get("images", []):
            data = get_image(
                img_info["filename"], img_info.get("subfolder", "")
            )
            images.append((img_info["filename"], data))
    return images


def collect_videos(outputs):
    """Extract all generated videos (gifs/mp4) from prompt outputs."""
    videos = []
    for node_id, node_output in outputs.items():
        for vid_info in node_output.get("gifs", []):
            data = get_image(
                vid_info["filename"], vid_info.get("subfolder", "")
            )
            videos.append((vid_info["filename"], data))
    return videos
