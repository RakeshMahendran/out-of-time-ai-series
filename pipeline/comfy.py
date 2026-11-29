"""Minimal ComfyUI HTTP client (stdlib only).

ComfyUI's API in four calls:
  POST /upload/image   put an input image into ComfyUI's input/ folder
  POST /prompt         queue an API-format workflow -> prompt_id
  GET  /history/<id>   empty until the job finishes, then lists the outputs
  GET  /view           download one output file
"""
import json
import os
import time
import uuid
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = os.environ.get("COMFY_URL", "http://127.0.0.1:8188")  # second instance: COMFY_URL=http://127.0.0.1:8189
WORKFLOWS = Path(__file__).parent / "workflows"


def load_workflow(name: str) -> dict:
    return json.loads((WORKFLOWS / name).read_text())


def _get(path: str) -> dict:
    with urllib.request.urlopen(BASE + path) as r:
        return json.loads(r.read())


def upload_image(path: Path) -> str:
    """Upload a local image; returns the name to use in a LoadImage node."""
    boundary = uuid.uuid4().hex
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{path.name}\"\r\n"
        f"Content-Type: image/png\r\n\r\n"
    ).encode() + path.read_bytes() + (
        f"\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue"
        f"\r\n--{boundary}--\r\n"
    ).encode()
    req = urllib.request.Request(BASE + "/upload/image", data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())["name"]


def run(workflow: dict, poll: float = 2.0) -> list[dict]:
    """Queue a workflow, wait for it, return the list of output images."""
    return run_any(workflow, poll).get("images", [])


def run_any(workflow: dict, poll: float = 2.0) -> dict[str, list[dict]]:
    """Queue a workflow, wait for it, return all outputs grouped by kind ("images", "audio", ...)."""
    req =urllib.request.Request(BASE + "/prompt", data=json.dumps({"prompt": workflow}).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            resp = json.loads(r.read())
    except urllib.error.HTTPError as e:  # 400 = validation error; the body says which node/input
        raise RuntimeError(f"ComfyUI rejected the workflow: {e.read().decode()[:2000]}") from None
    if resp.get("node_errors"):
        raise RuntimeError(f"ComfyUI rejected the workflow: {resp['node_errors']}")
    pid = resp["prompt_id"]
    while True:
        h = _get(f"/history/{pid}")
        if h:
            break
        time.sleep(poll)
    job = h[pid]
    if job["status"]["status_str"] != "success":
        raise RuntimeError(f"ComfyUI job failed: {json.dumps(job['status'])[:2000]}")
    grouped: dict[str, list[dict]] = {}
    for out in job["outputs"].values():
        for kind, items in out.items():
            if isinstance(items, list):
                grouped.setdefault(kind, []).extend(  # only saved outputs, not input previews
                    i for i in items if isinstance(i, dict) and "filename" in i and i.get("type") == "output")
    return grouped


def download(img: dict, dest: Path) -> Path:
    q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img["subfolder"], "type": img["type"]})
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(f"{BASE}/view?{q}") as r:
        dest.write_bytes(r.read())
    return dest
