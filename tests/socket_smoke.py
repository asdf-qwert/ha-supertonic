"""Exercise the real app process against a root-only Supervisor test socket."""
import http.server
import json
import os
from pathlib import Path
import socket
import socketserver
import subprocess
import sys
import tempfile


class Discovery(http.server.BaseHTTPRequestHandler):
    def address_string(self):
        return "local"

    def do_POST(self):
        assert self.path == "/discovery"
        assert self.headers["Authorization"] == "Bearer offline-test"
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        assert data == {"service": "wyoming", "config": {"uri": f"tcp://{socket.gethostname()}:10209"}}
        with socket.create_connection(("127.0.0.1", 10209), 3):
            pass
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"result":"ok","data":{}}')
        self.server.registered = True


with tempfile.TemporaryDirectory() as private:
    path = str(Path(private) / "supervisor.sock")
    with socketserver.UnixStreamServer(path, Discovery) as supervisor:
        os.chmod(path, 0o600)
        supervisor.timeout = 90
        supervisor.registered = False
        env = dict(os.environ, SUPERVISOR_TOKEN="offline-test", SUPERVISOR_SOCKET=path)
        with subprocess.Popen([sys.executable, "/app/server.py"], env=env) as speech:
            try:
                supervisor.handle_request()
                assert supervisor.registered
                status = Path(f"/proc/{speech.pid}/status").read_text()
                assert next(s for s in status.splitlines() if s.startswith("Uid:")).split()[1] == "65534"
                print("Discovery succeeded with a restricted socket and unprivileged speech service")
            finally:
                speech.terminate()
                try:
                    speech.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    speech.kill()
                    speech.wait()
