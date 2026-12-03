"""Atlas API 小工具（只用标准库）。key 从同目录的 .wlt_key 读取，不打印。
用法：
  atlas_api.py upload <file>                      -> 打印 assetId
  atlas_api.py run <task> <request.json> <out.json>  提交任务、轮询到完成、保存 operation
  atlas_api.py get <operation-id> <out.json>
  atlas_api.py download <url> <file>
"""
import json, sys, time, uuid, base64, urllib.request, urllib.error
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "https://api.atlas.worldlabs.ai/api/v2"
KEY = (HERE / ".wlt_key").read_text().strip()


def call(method, path, body=None, idem=None):
    req = urllib.request.Request(BASE + path, method=method)
    req.add_header("WLT-Api-Key", KEY)
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        req.add_header("Content-Type", "application/json")
    if idem:
        req.add_header("Idempotency-Key", idem)
    try:
        with urllib.request.urlopen(req, data, timeout=120) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code} {method} {path}: {e.read().decode()[:2000]}")


def upload(path):
    p = Path(path)
    r = call("POST", "/assets", {"asset": {"displayName": p.name, "base64": base64.b64encode(p.read_bytes()).decode()}})
    return r.get("assetId") or r.get("id") or r


def wait(op_id, out, timeout=1800):
    t0 = time.time()
    while True:
        op = call("GET", f"/operations/{op_id}")
        if op.get("done"):
            Path(out).write_text(json.dumps(op, indent=1, ensure_ascii=False))
            if op.get("error"):
                sys.exit(f"operation error: {json.dumps(op['error'])[:1500]}")
            return op
        if time.time() - t0 > timeout:
            sys.exit(f"timeout; operation {op_id} still running (not resubmitted)")
        print(f"  {int(time.time()-t0)}s state={op.get('metadata', {}).get('state')}", flush=True)
        time.sleep(8)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "upload":
        print(json.dumps(upload(sys.argv[2])))
    elif cmd == "run":
        task, req, out = sys.argv[2:5]
        body = json.loads(Path(req).read_text())
        sub = call("POST", f"/tasks:{task}", body, idem=f"{task}-{uuid.uuid4()}")
        print("operation", sub["id"], flush=True)
        Path(out + ".submitted").write_text(sub["id"])
        op = wait(sub["id"], out)
        print("done")
    elif cmd == "get":
        Path(sys.argv[3]).write_text(json.dumps(call("GET", f"/operations/{sys.argv[2]}"), indent=1))
    elif cmd == "download":
        with urllib.request.urlopen(sys.argv[2], timeout=300) as r:
            Path(sys.argv[3]).write_bytes(r.read())
