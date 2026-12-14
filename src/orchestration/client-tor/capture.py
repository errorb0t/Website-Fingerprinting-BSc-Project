import os
import subprocess
import signal

from fastapi import FastAPI

INTERFACE = "enp3s0"
PCAP_DIR = "/data/captures"

app = FastAPI()

proc: subprocess.Popen | None = None


@app.get("/start_capture/")
async def start_capture(capture_name: str, run: str):
    global proc
    if proc != None:
        return {"success": False, "error": "Previous tcpdump still running!"}
    os.makedirs(os.path.join(PCAP_DIR, run, ""), exist_ok=True)
    proc = subprocess.Popen(
        [
            "tcpdump",
            "-i",
            INTERFACE,
            f"host {os.environ['WF_IP']} and port 9001",
            "-w",
            os.path.join(PCAP_DIR, run, f"{capture_name}.pcap"),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    for line in proc.stderr:
        if "listening" in line.decode():
            # tcpdump is ready
            break
    return {"success": True}


@app.get("/stop_capture/")
async def stop_capture():
    global proc
    try:
        proc.send_signal(signal.SIGINT)
        proc.wait()
    except Exception:
        return {"success": False}
    else:
        return {"success": True}
    finally:
        proc = None
