import asyncio
import os

import csv
from hashlib import md5
from typing import Any

import pyshark


def find_home_ip(cap: pyshark.FileCapture):
    """Infer the client address using WG_CLIENT_IP or the Tor relay at WF_IP."""
    wireguard_client_ip = os.environ.get("WG_CLIENT_IP")
    tor_relay_ip = os.environ.get("WF_IP")
    if not (wireguard_client_ip or tor_relay_ip):
        raise ValueError("Set WG_CLIENT_IP for WireGuard or WF_IP for Tor captures.")

    for packet in cap:
        source_ip = packet["IP"].src
        destination_ip = packet["IP"].dst
        if wireguard_client_ip in (source_ip, destination_ip):
            return wireguard_client_ip
        if source_ip == tor_relay_ip:
            return destination_ip
        if destination_ip == tor_relay_ip:
            return source_ip
        raise ValueError("Capture address does not match WG_CLIENT_IP or WF_IP.")
    raise ValueError("Capture contains no packets.")


class PacketData:
    home_ip: str
    procotol: str
    length: int
    source_ip: str
    dest_ip: str
    source_port: str
    dest_port: str
    direction: bool  # True: Forward
    timestamp: float
    relative_timestamp_trace: float | None
    relative_timestamp_conn: float | None
    packet: Any

    def __init__(self, home_ip, packet):
        self.home_ip = home_ip
        if "TCP" in packet:
            self.protocol = "TCP"
        elif "UDP" in packet:
            self.protocol = "UDP"
        else:
            print("whats going on?", packet.layers)
            assert False
        self.length = len(packet)
        self.timestamp = float(packet.frame_info.time_epoch)

        if packet["IP"].src == self.home_ip:
            self.source_ip = packet["IP"].src
            self.dest_ip = packet["IP"].dst
            self.source_port = packet[self.protocol].srcport
            self.dest_port = packet[self.protocol].dstport
            self.direction = True
        else:
            self.source_ip = packet["IP"].dst
            self.dest_ip = packet["IP"].src
            self.source_port = packet[self.protocol].dstport
            self.dest_port = packet[self.protocol].srcport
            self.direction = False

    def __repr__(self):
        return str(self.length) + ">" if self.direction else "<" + str(self.length)

    def key(self):
        return self.source_ip, self.dest_ip, self.source_port, self.dest_port

    def id(self) -> str:
        return md5(str(self.key()).encode()).hexdigest()

    def csvrow(self) -> list:
        return [
            self.id(),
            self.source_ip,
            self.dest_ip,
            self.source_port,
            self.dest_port,
            self.relative_timestamp_trace,
            self.relative_timestamp_conn,
            self.length,
            1 if self.direction else -1,
        ]

    def csvtuple(self) -> list:
        return [
            self.relative_timestamp_trace,
            self.length * (1 if self.direction else -1),
        ]


def pcap_to_csv(pcap_dir: str, file_stem: str, out_dir: str, label: str):
    cap = pyshark.FileCapture(os.path.join(pcap_dir, f"{file_stem}.pcap"))
    connections: dict[tuple, list[PacketData]] = {}
    packetdatas: list[PacketData] = []

    home_ip = find_home_ip(cap)

    # build connections dict
    latest_timestamp = float(cap[0].frame_info.time_epoch)
    for packet in cap:
        if "ICMP" in packet:
            continue
        packetdata = PacketData(home_ip, packet)
        packetdata.relative_timestamp_trace = packetdata.timestamp - latest_timestamp
        latest_timestamp = packetdata.timestamp
        packetdatas.append(packetdata)
        if packetdata.key() in connections.keys():
            connections[packetdata.key()].append(packetdata)
        else:
            connections[packetdata.key()] = [packetdata]
    cap.close()

    # add relative timestamps per-connection
    for connection in connections.values():
        latest_timestamp = connection[0].timestamp
        for packetdata in connection:
            packetdata.relative_timestamp_conn = packetdata.timestamp - latest_timestamp
            latest_timestamp = packetdata.timestamp

    # export to CSV
    with open(os.path.join(out_dir, f"{file_stem}.csv"), "w") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(
            [
                "id",
                "source_ip",
                "dest_ip",
                "source_port",
                "dest_port",
                "rel_timestamp_trace",
                "rel_timestamp_conn",
                "length",
                "direction",
                "label",
            ]
        )
        for packetdata in packetdatas:
            writer.writerow(packetdata.csvrow() + [label])


def pcap_to_row(pcap_dir: str, file_stem: str) -> list:

    # Ensure this thread has an event loop to prevent cleanup issues later
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    cap = pyshark.FileCapture(os.path.join(pcap_dir, f"{file_stem}.pcap"))
    packetdatas: list[PacketData] = []

    try:
        home_ip = find_home_ip(cap)
        latest_timestamp = float(cap[0].frame_info.time_epoch)
        for packet in cap:
            if "ICMP" in packet:
                continue
            packetdata = PacketData(home_ip, packet)
            packetdata.relative_timestamp_trace = (
                packetdata.timestamp - latest_timestamp
            )
            latest_timestamp = packetdata.timestamp
            packetdatas.append(packetdata)
    finally:
        cap.close()

    # export to row
    row = []
    for packetdata, idx in zip(packetdatas, range(5000)):
        row = row + packetdata.csvtuple()
    row = row + [0] * (10000 - len(row))
    return row
