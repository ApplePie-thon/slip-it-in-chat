"""Small HTTP integration test for room-code creation and joining (stdlib only)."""
import json
import os
import subprocess
import time
import urllib.error
import urllib.request

PORT = "3037"
BASE = f"http://127.0.0.1:{PORT}"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def request(path, payload=None, token=None):
    data = json.dumps(payload or {}).encode() if payload is not None else None
    req = urllib.request.Request(
        BASE + path,
        data=data,
        headers={**({"Content-Type": "application/json"} if data is not None else {}), **({"X-Player-Token": token} if token else {})},
        method="POST" if data is not None else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=3) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)


server = subprocess.Popen(
    ["python", "local_server.py"], cwd=ROOT,
    env={**os.environ, "PORT": PORT},
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
try:
    for _ in range(50):
        try:
            request("/api/diagnostics")
            break
        except Exception:
            time.sleep(0.1)
    status, host = request("/api/create", {"name": "Host"})
    assert status == 200
    code = host["state"]["code"]

    status, guest = request("/api/join", {"name": "Guest", "code": code.lower()})
    assert status == 200 and len(guest["state"]["players"]) == 2

    status, guest2 = request("/api/join", {"name": "Guest 2", "code": code[:2] + "-" + code[2:]})
    assert status == 200 and len(guest2["state"]["players"]) == 3

    status, missing = request("/api/join", {"name": "Guest", "code": "ZZZZZ"})
    assert status == 404
    assert missing["debug"]["knownRoomCodes"] == [code]

    status, started = request("/api/start", {"code": code, "token": host["token"]})
    assert status == 200, started
    before = started["state"]["secondsLeft"]
    time.sleep(1.15)
    status, tick = request("/api/state?code=" + code, token=host["token"])
    assert status == 200
    after = tick["state"]["secondsLeft"]
    assert 0 <= before - after <= 2, f"timer dropped {before-after} seconds in about 1.15s"
    print("PASS: room join normalization/diagnostics and timer ticks approximately once per second")
finally:
    server.terminate()
    server.wait(timeout=5)
