"""Run this check on an InstaBox machine through InstaBox's MCP server.

Usage: python3 instabox_run.py MACHINE
Needs the instabox CLI, signed in. Files go in ~/vetscore-demo on the machine.
The machine needs Docker (the default template has it).
A paused machine is paused again afterwards. A running one is left running.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
MACHINE = sys.argv[1]
DOCKER = "S=; docker info >/dev/null 2>&1 || S=sudo; "
server = subprocess.Popen(["instabox", "mcp", "start"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, text=True)
count = 0


def send(message):
    server.stdin.write(json.dumps(message) + "\n")
    server.stdin.flush()


def request(method, params):
    global count
    count += 1
    send({"jsonrpc": "2.0", "id": count, "method": method, "params": params})
    for line in server.stdout:
        reply = json.loads(line)
        if reply.get("id") == count:
            return reply
    sys.exit("The MCP server closed. Are you signed in? Try: instabox login")


def call(tool, label, **args):
    began = time.time()
    reply = request("tools/call", {"name": tool, "arguments": {"machine": MACHINE, **args}})
    result = reply.get("result", {})
    out = result.get("structuredContent") or {}
    print(f"[{time.time() - began:5.1f}s] {tool}: {label}", flush=True)
    if "error" in reply or result.get("isError") or out.get("exitCode"):
        sys.exit(json.dumps(reply)[:2000])
    return out


def main():
    began = time.time()
    request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                           "clientInfo": {"name": "vetscore-check", "version": "1"}})
    send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    info = call("get_machine", MACHINE)
    was_paused = info.get("machine", info).get("state") == "suspended"
    try:
        if was_paused:
            call("resume_machine", "wake it")
        home = call("exec", "find home", cmd="echo $HOME")["stdout"].strip()
        folder = f"{home}/vetscore-demo"
        for name in ("run.sh", "check.py", "requirements.txt", "Dockerfile"):
            call("write_file", name, path=f"{folder}/{name}", parents=True,
                 content=(HERE / name).read_text())
        call("exec", "build a clean container", cwd=folder, timeout_seconds=400,
             cmd=DOCKER + "$S docker build -q --no-cache -t vetscore-check .")
        out = call("exec", "run the check", timeout_seconds=300,
                   cmd=DOCKER + "$S docker run --rm --cap-drop ALL "
                                "--security-opt no-new-privileges vetscore-check")
        print("\n" + out["stdout"])
    finally:
        if was_paused:
            call("suspend_machine", "pause it again")
    print(f"Total: {time.time() - began:.0f}s")


if __name__ == "__main__":
    try:
        main()
    finally:
        server.terminate()
