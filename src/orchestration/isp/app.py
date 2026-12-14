import os
import subprocess
import signal

from fastapi import FastAPI

WG_INTERFACE = "wg0"
BRIDGE_PORT = 9001
PCAP_DIR = "captures"

app = FastAPI()

proc: subprocess.Popen | None = None


@app.get("/start_capture/")
async def start_capture(capture_name: str, browser: str, run: str):
    global proc
    if proc != None:
        return {"success": False, "error": "Previous tcpdump still running!"}
    os.makedirs(os.path.join(PCAP_DIR, run, ""), exist_ok=True)
    if browser == "firefox":
        # listen on wireguard interface
        args = [
            "tcpdump",
            "-i",
            WG_INTERFACE,
            "-w",
            os.path.join(PCAP_DIR, run, f"{capture_name}_isp.pcap"),
        ]
    elif browser == "tor":
        # listen on obfs4proxy port
        args = [
            "tcpdump",
            f"net {os.environ['STARLINK_WORKSTATION']} and port {BRIDGE_PORT}",
            "-w",
            os.path.join(PCAP_DIR, run, f"{capture_name}_isp.pcap"),
        ]
    proc = subprocess.Popen(
        args,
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
