import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock

from parse_pcap import pcap_to_row

parser = argparse.ArgumentParser(
    description="Convert captures from a run into a feature CSV.",
    epilog="Set WG_CLIENT_IP to the WireGuard client address or WF_IP to the Tor relay address.",
)
parser.add_argument("-i", "--input")
parser.add_argument("-o", "--outfile")
parser.add_argument("-d", "--dataset")
args = parser.parse_args()
in_dir = Path(args.input).absolute()
outfile = Path(args.outfile).absolute()
local_dataset = args.dataset != "isp"

with open(in_dir / "page_loads.csv", "r", newline="") as csvfile:
    page_loads = csv.DictReader(csvfile)
    header = page_loads.fieldnames
    assert header
    page_loads = list(page_loads)

# create final CSV file
if not (outfile).exists():
    with open(outfile, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(
            [tup for i in range(5000) for tup in ("dur" + str(i), "len" + str(i))]
            + [key for key in header if key.startswith("weather") and not "time" in key]
            + ["label"]
        )

# keep track of processed PCAPs
if not (in_dir / "processed.txt").exists():
    open(in_dir / "processed.txt", "w").close()

outfile_lock = Lock()
processed_lock = Lock()


def process_page_load(page_load):
    if page_load["loading_success"] == False:
        print(page_load["error_message"])
        return

    if local_dataset:
        filename = f"{page_load["batch"]}_{page_load["hash"]}.pcap"
    else:
        filename = f"{page_load["batch"]}_{page_load["hash"]}_isp.pcap"

    with processed_lock:
        with open(in_dir / "processed.txt", "r") as file:
            if filename in file.read():
                return

    label = page_load["hash"]
    file = in_dir / filename

    weather_info = [
        val
        for key, val in page_load.items()
        if key.startswith("weather") and not "time" in key
    ]

    print(f"Parsing {file.stem}")
    try:
        row = pcap_to_row(str(in_dir), file.stem) + weather_info + [label]
    except Exception as e:
        with open("errors.txt", "a") as f:
            f.write(f"{file.absolute()}: {e}\n")
        return

    with outfile_lock:
        with open(outfile, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(row)

    with processed_lock:
        with open(in_dir / "processed.txt", "a") as f:
            f.write(filename)


with ThreadPoolExecutor(max_workers=8) as executor:
    executor.map(process_page_load, page_loads)
