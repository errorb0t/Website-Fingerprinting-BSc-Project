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
RUN apt-get install -y firefox 
RUN apt-get install -y python3-pip
RUN apt-get install -y wireguard-tools gettext-base
RUN apt-get install -y iputils-ping
RUN apt-get update --fix-missing

# Geckodriver
ARG GECKODRIVER_VERSION=0.36.0

RUN wget -q https://github.com/mozilla/geckodriver/releases/download/v${GECKODRIVER_VERSION}/geckodriver-v${GECKODRIVER_VERSION}-linux64.tar.gz \
 && tar -xzf geckodriver-v${GECKODRIVER_VERSION}-linux64.tar.gz -C /usr/local/bin \
 && chmod +x /usr/local/bin/geckodriver \
 && rm geckodriver-v${GECKODRIVER_VERSION}-linux64.tar.gz

# Python packages
RUN python3 -m pip install selenium pyvirtualdisplay fastapi[standard] uvicorn --break-system-packages
COPY capture.py capture.py
COPY client.py client.py

# Cleanup
RUN rm -rf /var/lib/apt/lists/*

CMD ["bash", "-c", "umask 077; envsubst '${WF_IP}' < /run/wireguard/wg0.conf > /etc/wireguard/wg0.conf && wg-quick up wg0 && uvicorn client:app --uds /shared/client_firefox.sock & uvicorn capture:app --uds /shared/capture_firefox.sock && wait"]
