from argparse import ArgumentParser
import csv
from datetime import datetime
from functools import wraps
from hashlib import md5
import json
import os
import subprocess
from time import sleep

import httpx

from weather import Weather
from websites import websites

CLIENT_FIREFOX_SOCKET_PATH = "/shared/client_firefox.sock"
CAPTURE_FIREFOX_SOCKET_PATH = "/shared/capture_firefox.sock"
CLIENT_TOR_SOCKET_PATH = "/shared/client_tor.sock"
CAPTURE_TOR_SOCKET_PATH = "/shared/capture_tor.sock"

WF_IP = os.environ["WF_IP"]
WF_ISP = f"http://{WF_IP}:8000"

N_WEBSITES = 100

parser = ArgumentParser()
parser.add_argument("-c", "--count", help="The number of batches to process")
parser.add_argument("-b", "--browser", help="The browser to use (tor or firefox)")
args = parser.parse_args()
N_BATCHES = int(args.count)
BROWSER = args.browser


def retry_on_error(max_attempts=5):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except:
                    if attempt < max_attempts - 1:
                        print(
                            f"{func.__name__} failed (attempt {attempt + 1}/{max_attempts}). Retrying in 1s"
                        )
                        sleep(1)
                    else:
                        print(f"{func.__name__} failed after {max_attempts} attempts")
                        raise

        return wrapper

    return decorator


def load_website(website):
    res_bytes = client.get(
        f"http://localhost/load_website/?website={website}&run={run}&keylogfile={batch}.sslkeys",
        timeout=None,
    )
    res: dict = json.loads(res_bytes.content)
    return res["success"], res["error"] if "error" in res.keys() else ""


@retry_on_error()
def start_remote_capture(capture_name: str):
    res_bytes = remote_capture_client.get(
        WF_ISP
        + f"/start_capture/?capture_name={capture_name}&browser={BROWSER}&run={run}"
    )
    res: dict = json.loads(res_bytes.content)
    assert res["success"]


@retry_on_error()
def start_local_capture(capture_name: str):
    res_bytes = capture.get(
        f"http://localhost/start_capture/?capture_name={capture_name}&run={run}"
    )
    res: dict = json.loads(res_bytes.content)
    assert res["success"]


@retry_on_error()
def stop_remote_capture():
    res_bytes = remote_capture_client.get(WF_ISP + "/stop_capture/")
    res: dict = json.loads(res_bytes.content)
    assert res["success"]


@retry_on_error()
def stop_local_capture():
    res_bytes = capture.get("http://localhost/stop_capture/")
    res: dict = json.loads(res_bytes.content)
    assert res["success"]


if __name__ == "__main__":
    if BROWSER == "firefox":
        client = httpx.Client(
            transport=httpx.HTTPTransport(uds=CLIENT_FIREFOX_SOCKET_PATH, retries=3),
            timeout=30.0,
        )
        capture = httpx.Client(
            transport=httpx.HTTPTransport(uds=CAPTURE_FIREFOX_SOCKET_PATH, retries=3),
            timeout=30.0,
        )
    elif BROWSER == "tor":
        client = httpx.Client(
            transport=httpx.HTTPTransport(uds=CLIENT_TOR_SOCKET_PATH, retries=3),
            timeout=30.0,
        )

        capture = httpx.Client(
            transport=httpx.HTTPTransport(uds=CAPTURE_TOR_SOCKET_PATH, retries=3),
            timeout=30.0,
        )
    else:
        print("Browser must be one of tor or firefox")
        assert False
    remote_capture_client = httpx.Client(
        transport=httpx.HTTPTransport(retries=3), timeout=30.0
    )
    weather_client = Weather()

    run = datetime.now().isoformat(timespec="minutes").replace(":", "_")
    os.makedirs(f"/data/captures/{run}", exist_ok=True)
    csv_path = f"/data/captures/{run}/page_loads.csv"
    fieldnames = [
        "batch",
        "website",
        "hash",
        "browser",
        "weather_time",
        "weather_interval",
        "weather_temperature_2m",
        "weather_relative_humidity_2m",
        "weather_pressure_msl",
        "weather_cloud_cover_low",
        "weather_cloud_cover_mid",
        "weather_cloud_cover_high",
        "weather_wind_speed_10m",
        "weather_wind_speed_80m",
        "weather_shortwave_radiation",
        "weather_direct_radiation",
        "weather_diffuse_radiation",
        "weather_precipitation",
        "weather_snowfall",
        "weather_rain",
        "weather_showers",
        "weather_visibility",
        "weather_is_day",
        "loading_success",
        "error_message",
    ]
    with open(csv_path, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames,
            quoting=csv.QUOTE_MINIMAL,
        )
        writer.writeheader()

    for iteration in range(N_BATCHES):

        # Wait for good weather
        while True:
            weather = weather_client.get_openmeteo()
            sky_clear = (
                weather["snowfall"] == 0
                and weather["rain"] == 0
                and weather["showers"] == 0
                and weather["cloud_cover_low"] <= 70
                and weather["cloud_cover_mid"] <= 70
                and weather["cloud_cover_high"] < 50
            )
            if sky_clear:
                break
            # Try again in 15min
            print("Sky not clear, trying again in 15min")
            sleep(900)

        # the first page load does a lot of other stuff
        batch = "warmup"
        success, error_msg = load_website("https://google.com")

        page_loads: list[dict] = []
        website_hashes = [md5(w.encode()).hexdigest() for w in websites]
        batch = f"batch_{BROWSER}_{iteration}"

        for website, hash, _ in zip(websites, website_hashes, range(N_WEBSITES)):

            weather = weather_client.get_openmeteo()
            start_remote_capture(batch + "_" + hash)
            start_local_capture(batch + "_" + hash)
            success, error_msg = load_website(website)
            stop_remote_capture()
            stop_local_capture()

            page_load = {}
            page_load["batch"] = batch
            page_load["website"] = website
            page_load["hash"] = hash
            page_load["browser"] = BROWSER
            for k, v in weather.items():
                page_load["weather_" + k] = v
            page_load["loading_success"] = success
            page_load["error_message"] = error_msg
            page_loads.append(page_load)

            print(
                BROWSER,
                "loaded website",
                website + ",",
                "success:",
                str(success) + ",",
                "error message:",
                error_msg,
            )

        # save results
        with open(csv_path, "a", newline="") as file:
            writer = csv.DictWriter(file, fieldnames, quoting=csv.QUOTE_MINIMAL)
            writer.writerows(page_loads)

        # pull pcaps from VM
        subprocess.run(
            [
                "rsync",
                "-rvz",
                "--remove-source-files",
                f"root@{WF_IP}:/root/captures/{run}",
                f"/data/captures/",
            ],
            check=True,
        )
