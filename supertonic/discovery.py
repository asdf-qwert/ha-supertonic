"""Supervisor discovery over the per-app Unix socket or legacy TCP."""
import http.client
import json
import logging
import os
import socket
import sys
import time

PORT = 10209


class UnixConnection(http.client.HTTPConnection):
    def __init__(self, path):
        super().__init__("supervisor", timeout=5)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(self.path)


def register(port):
    token = os.environ.get("SUPERVISOR_TOKEN")
    if not token:
        return False
    path = os.environ.get("SUPERVISOR_SOCKET")
    uri = f"tcp://{socket.gethostname()}:{port}"
    body = json.dumps({"service": "wyoming", "config": {"uri": uri}})
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    for delay in (0, 2, 5, 15, 30):
        if delay:
            time.sleep(delay)
        conn = UnixConnection(path) if path else http.client.HTTPConnection("supervisor", timeout=5)
        try:
            conn.request("POST", "/discovery", body, headers)
            reply = conn.getresponse()
            data = json.loads(reply.read(16384))
            if 200 <= reply.status < 300 and data.get("result") == "ok":
                logging.info("Wyoming discovery registered")
                return True
            logging.warning("Supervisor discovery returned HTTP %d", reply.status)
        except (OSError, http.client.HTTPException, ValueError, AttributeError) as exc:
            logging.warning("Discovery unavailable (%s)", type(exc).__name__)
        finally:
            conn.close()
    logging.warning("Use the Wyoming integration with %s", uri)
    return False


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    # The unprivileged process can only signal readiness. No URLs or data
    # from Wyoming clients are accepted by this helper.
    if sys.stdin.buffer.read(1) == b"1":
        sys.exit(0 if register(PORT) else 1)
