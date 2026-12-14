FROM ubuntu:24.04

# Environment Variables
ENV DEBIAN_FRONTEND=noninteractive

# UDS path
VOLUME ["/shared"]

# apt packages
RUN apt-get update --fix-missing
RUN apt-get install -y vim nano curl iproute2
RUN apt-get install -y wget
RUN apt-get install -y xvfb
RUN apt-get install -y libgtk-3-0
RUN apt-get install -y libasound2t64
RUN apt-get install -y tcpdump
RUN apt-get install -y tor
RUN apt-get install -y obfs4proxy
RUN apt-get install -y python3-pip
RUN apt-get install -y wireguard-tools
RUN apt-get install -y iputils-ping
RUN apt-get update --fix-missing

# Geckodriver
ARG GECKODRIVER_VERSION=0.31.0

RUN wget -q https://github.com/mozilla/geckodriver/releases/download/v${GECKODRIVER_VERSION}/geckodriver-v${GECKODRIVER_VERSION}-linux64.tar.gz \
 && tar -xzf geckodriver-v${GECKODRIVER_VERSION}-linux64.tar.gz -C /usr/local/bin \
 && chmod +x /usr/local/bin/geckodriver \
 && rm geckodriver-v${GECKODRIVER_VERSION}-linux64.tar.gz

# Tor
ARG TOR_BROWSER_VERSION=15.0.4

RUN wget -q https://dist.torproject.org/torbrowser/${TOR_BROWSER_VERSION}/tor-browser-linux-x86_64-${TOR_BROWSER_VERSION}.tar.xz \  
&& tar -xf tor-browser-linux-x86_64-${TOR_BROWSER_VERSION}.tar.xz \
&& rm tor-browser-linux-x86_64-${TOR_BROWSER_VERSION}.tar.xz
COPY torrc /etc/tor/torrc
# we now have tor-browser/

# Python packages
# We're mildly downgrading selenium because of tbselenium incompatibilities
RUN python3 -m pip install selenium==4.39.0 tbselenium pyvirtualdisplay fastapi[standard] uvicorn --break-system-packages
COPY capture.py capture.py
COPY client.py client.py

# Cleanup
RUN rm -rf /var/lib/apt/lists/*


CMD ["bash", "-c", "tor --Bridge \"${WF_IP}:9001\" & uvicorn client:app --uds /shared/client_tor.sock & uvicorn capture:app --uds /shared/capture_tor.sock && wait"]

