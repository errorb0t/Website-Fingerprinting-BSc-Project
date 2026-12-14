# Notebooks

These notebooks explore how weather relates to packet timing and size in the Firefox (WireGuard) and Tor captures. Each has a local and a remote version, corresponding to the two capture points. The `_grid_plots` versions also save PDF figures to `figures/`.

To rerun one, install the packages in [requirements.txt](requirements.txt) and set `DATASET_CSV` near the top of the notebook to the matching `filtered.csv` from the [PCAP pipeline](../src/pcap_parsing/README.md). Relative paths are resolved from the notebook kernel’s working directory.

Much of the notebook code, especially the Matplotlib code, was written with AI assistance.
