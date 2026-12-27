import os
from flask import Flask, render_template, request, jsonify, send_file
from urllib.request import Request, urlopen
from urllib.error import URLError
import json

app = Flask(__name__)
CONFIG_PATH = os.environ.get("CONFIG_PATH", "/data/config.json")
XMRIG_RELEASE_API = "https://api.github.com/repos/xmrig/xmrig/releases/latest"

def load_config():
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return {"wallet": "", "pool": "pool.supportxmr.com:443", "worker": "worker01", "threads": 4}

def save_config(data):
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

@app.get("/")
def index():
    return render_template("index.html", config=load_config())

@app.get("/api/config")
def get_config():
    return jsonify(load_config())

@app.post("/api/config")
def update_config():
    body = request.get_json(silent=True) or {}
    wallet = str(body.get("wallet", "")).strip()
    pool = str(body.get("pool", "")).strip()
    worker = str(body.get("worker", "worker01")).strip()
    try:
        threads = int(body.get("threads", 4))
    except (TypeError, ValueError):
        return jsonify(error="线程数必须是整数"), 400
    if not pool or threads < 1 or threads > 256:
        return jsonify(error="请填写有效矿池，并将线程数设为 1–256"), 400
    if len(wallet) > 200 or len(pool) > 255 or len(worker) > 64:
        return jsonify(error="输入内容过长"), 400
    config = {"wallet": wallet, "pool": pool, "worker": worker, "threads": threads}
    save_config(config)
    return jsonify(ok=True, config=config)

@app.get("/api/releases")
def releases():
    req = Request(XMRIG_RELEASE_API, headers={"User-Agent": "XMR-Docker-Manager"})
    try:
        with urlopen(req, timeout=12) as response:
            release = json.load(response)
        assets = []
        for asset in release.get("assets", []):
            name = asset.get("name", "")
            if name.lower().endswith((".zip", ".tar.gz", ".tar.bz2", ".7z")):
                assets.append({
                    "name": name,
                    "url": asset.get("browser_download_url", ""),
                    "size": asset.get("size", 0)
                })
        return jsonify(version=release.get("tag_name", "unknown"),
                       page=release.get("html_url", ""),
                       assets=assets)
    except (URLError, TimeoutError, ValueError) as exc:
        return jsonify(error=f"无法获取 GitHub Releases：{exc}"), 502

@app.get("/health")
def health():
    return jsonify(status="ok")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
