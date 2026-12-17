"""Qualification only. Test actual container constraints before trusted render."""
import os
import socket
from pathlib import Path
import sys
assert os.geteuid()==10001
assert not Path("/var/run/docker.sock").exists()
assert not Path("/run/secrets").exists()
assert not any(k in os.environ for k in ("GITHUB_TOKEN","OPENAI_API_KEY","PA_TEST_DSN","DATABASE_URL","YOUTUBE_TOKEN"))
try:
    Path("/app/forbidden-write").write_text("probe")
except OSError:
    pass
else:
    raise RuntimeError("root filesystem unexpectedly writable")
try:
    with socket.create_connection(("192.0.2.1",443),timeout=1):
        raise RuntimeError("unexpected external network")
except OSError:
    pass
interfaces={p.name for p in Path("/sys/class/net").iterdir()}
assert interfaces=={"lo"},interfaces
status=Path("/proc/self/status").read_text()
assert "NoNewPrivs:\t1" in status
assert "CapEff:\t0000000000000000" in status
print("ISOLATION_PROBE_PASS uid=10001 network=loopback root=readonly caps=none",file=sys.stderr)
