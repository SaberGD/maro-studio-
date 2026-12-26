"""Exercise the packaged stdio helper in a temporary user profile."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

with tempfile.TemporaryDirectory() as home:
    root = Path(home) / ".horix-one" / "agents"
    root.mkdir(parents=True)
    env = dict(os.environ, HOME=home, USERPROFILE=home)
    design = dict(width=1080, height=1350, layers=[
        dict(kind="rect", x=0, y=0, w=1080, h=1350, color="#800020"),
        dict(kind="text", x=30, y=30, w=800, h=160, text="صمّم فكرتك", color="#ffffff")
    ])

    def request(i, method, **params):
        return json.dumps(dict(jsonrpc="2.0", id=i, method=method, params=params)) + "\n"

    init = request(1, "initialize", protocolVersion="2025-06-18")
    listing = request(2, "tools/list")
    call = request(3, "tools/call", name="horix_design", arguments=design)
    for agent in ("code", "cursor", "desktop"):
        cmd = [sys.argv[1], agent]
        output = subprocess.run(cmd, input=init + listing + call, env=env, timeout=10,
                                check=True, text=True, capture_output=True)
        a, b, c = [json.loads(line)["result"] for line in output.stdout.splitlines()]
        assert a["protocolVersion"] == "2025-06-18"
        assert b["tools"][0]["name"] == "horix_design"
        assert c["isError"]
        (root / agent).touch()
        (root / "alive").touch()
        with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env,
                              text=True, encoding="utf-8") as proc:
            try:
                proc.stdin.write(listing + call)
                proc.stdin.flush()
                for _ in range(100):
                    jobs = list(root.glob("*.job"))
                    if jobs:
                        break
                    time.sleep(.05)
                job, = jobs
                assert json.loads(job.read_text(encoding="utf-8")) == {"agent": agent, "args": design}
                job.unlink()
                tmp = job.with_suffix(".tmp")
                tmp.write_text('{"opened":"example.svg"}', encoding="utf-8")
                tmp.rename(job.with_suffix(".reply"))
                result = proc.communicate(timeout=5)[0]
                last = json.loads(result.splitlines()[-1])["result"]
                assert not last["isError"] and "example.svg" in last["content"][0]["text"]
                assert (root / (agent + ".seen")).exists()
            finally:
                if proc.poll() is None:
                    proc.kill()
