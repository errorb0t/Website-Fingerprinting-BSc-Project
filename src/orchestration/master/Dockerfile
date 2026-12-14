FROM ubuntu:24.04

# Environment Variables
ENV DEBIAN_FRONTEND=noninteractive

# UDS path
VOLUME ["/shared"]

# apt packages
RUN apt-get update --fix-missing
RUN apt-get install -y vim nano curl iproute2 rsync openssh-client
RUN apt-get install -y python3-pip
RUN apt-get update --fix-missing

RUN python3 -m pip install httpx requests requests-cache retry-requests --break-system-packages
COPY master.py master.py
COPY weather.py weather.py
COPY websites.py websites.py
COPY tranco_W4VP9.csv tranco.csv

# Cleanup
RUN rm -rf /var/lib/apt/lists/*

CMD ["sleep", "infinity"]
