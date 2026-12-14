# Traffic Generation setup

## Overview

- The `master` container is responsible for coordination: Record the weather, start all traffic captures, perform the page load.
- The `client-tor` and `client-firefox` containers are responsible for loading webpages via the respective browsers.
- The `/isp` script is responsible for capturing traffic at the post-satellite-hop VM.
- Traffic also gets captured locally inside the `client-tor` and `client-firefox` containers.
- To keep traffic clean, local communication between `master` and the clients happens over UNIX Domain Sockets (UDS) in `/shared`.
- The PCAP files and the `.csv` files with all page load information get saved to `/data`.

## Setup

### File requirements

- Create `/shared`, `/data/captures` and `/data/page_loads` directories on the local host system.

### Preparing the VM

- Add firewall rules for the `client-tor` and `client-firefox` IPs to allow HTTP (needed for `master`) and obfs4proxy (needed for `client-tor`) traffic.
- Set `WF_IP` to the remote capture VM's IPv4 address in a local `.env` file beside `docker-compose.yml`.
- Compose defaults to latitude `51.489571`, longitude `7.406457`, and METAR airport code `EDLW`. To override them, set `WEATHER_LATITUDE` and `WEATHER_LONGITUDE` in decimal degrees and `WEATHER_AIRPORT_CODES` to one ICAO code or a comma-separated list in the same `.env` file.
- Supply your own `wg0.conf` beside `docker-compose.yml` with your local WireGuard settings and keys. Use `Endpoint = ${WF_IP}:51820` and reference `${WF_IP}` in any routes to that host.
- Set `STARLINK_WORKSTATION` to the source network in CIDR notation on the remote VM.

## Starting containers and capturing traffic

- From this directory, run `sudo docker compose up -d --build`. This will start all three local containers.
- From the `master` container (e.g. `sudo docker exec -it wf-master bash`), run `python3 master.py`.
