# PCAP parsing

These scripts turn a run’s `.pcap` files and `page_loads.csv` into a feature CSV for the [notebooks](../../notebooks/README.md). The parser extracts packet timing and signed packet lengths and adds the logged weather fields. The filter drops near-empty traces, packet length outliers, and labels with too few valid samples or known duplicates.

You’ll need TShark and the Python packages `pyshark`, `numpy`, and `pandas`. Set `WG_CLIENT_IP` to the WireGuard client address for Firefox captures, or `WF_IP` to the Tor relay address for Tor captures.

From this directory, run:

```bash
bash parse_and_filter.sh /path/to/run unfiltered.csv filtered.csv
```

The wrapper uses local captures by default. Add `isp` as the last argument for remote captures. It keeps `unfiltered.csv` so you can rerun the filter separately.
