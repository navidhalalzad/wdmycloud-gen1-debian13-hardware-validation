#!/usr/bin/env python3
"""Reconstructed lab helper. TFTP is external. Dry-run unless explicitly armed."""
from __future__ import annotations
import argparse
import ipaddress
import re
import threading
import time

MAC_PATTERN = re.compile(r"(?:[0-9a-f]{2}:){5}[0-9a-f]{2}", re.I)

def validate(host_ip: str, nas_ip: str, nas_mac: str) -> None:
    host, target = map(ipaddress.IPv4Address, (host_ip, nas_ip))
    network = ipaddress.IPv4Network(f"{host}/24", strict=False)
    if not (host.is_private and target.is_private):
        raise ValueError("use a private isolated IPv4 subnet")
    if target not in network or target == host or any(
        address in (network.network_address, network.broadcast_address)
        for address in (host, target)
    ):
        raise ValueError("use distinct host addresses on the same /24")
    if not MAC_PATTERN.fullmatch(nas_mac) or int(nas_mac[:2], 16) & 1 or nas_mac == "00:00:00:00:00:00":
        raise ValueError("NAS MAC must be a nonzero unicast MAC")

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--interface", required=True)
    p.add_argument("--host-ip", required=True)
    p.add_argument("--nas-ip", required=True)
    p.add_argument("--nas-mac", required=True)
    p.add_argument("--seconds", type=int, default=120, choices=range(10, 901), metavar="10..900")
    p.add_argument("--send", action="store_true")
    p.add_argument("--isolated-link", action="store_true", help="confirm dedicated physical link and no other DHCP service")
    args = p.parse_args()
    validate(args.host_ip, args.nas_ip, args.nas_mac)
    from scapy.all import (ARP, BOOTP, DHCP, Ether, ICMP, IP, Raw, UDP, AsyncSniffer, conf, sendp)
    if not conf.use_pcap:
        p.error("working Npcap/libpcap required")
    iface = conf.ifaces.dev_from_name(args.interface)
    mac = iface.mac.lower()
    target = args.nas_mac.lower()
    if args.host_ip not in iface.ips.get(4, []) or not MAC_PATTERN.fullmatch(mac) or mac == target:
        p.error("interface address/MAC verification failed")
    beacon = Ether(src=mac, dst=target)/IP(src=args.host_ip, dst="255.255.255.255")/ICMP(type=8, code=0)/Raw(b"WD-ICMP-BEACON")
    print(f"Interface: {iface.name}; host: {args.host_ip}; NAS: {args.nas_ip}; NAS MAC: {target}", flush=True)
    if not args.send:
        print("DRY RUN — NO PACKETS SENT")
        beacon.show2()
        return
    if not args.isolated_link:
        p.error("--send requires --isolated-link; disable other DHCP services first")
    target_bytes = bytes.fromhex(target.replace(":", ""))
    ready = threading.Event()

    def respond(packet):
        if not (Ether in packet and BOOTP in packet and DHCP in packet):
            return
        if packet[Ether].src.lower() != target or bytes(packet[BOOTP].chaddr)[:6] != target_bytes:
            return
        bootp = packet[BOOTP]
        if bootp.op != 1 or bootp.htype != 1 or bootp.hlen != 6:
            return
        opts = dict(x for x in packet[DHCP].options if isinstance(x, tuple) and len(x) == 2)
        kind = opts.get("message-type")
        if kind not in (1, 3):
            return
        if kind == 3 and (opts.get("server_id") not in (None, args.host_ip) or
                          opts.get("requested_addr") not in (None, args.nas_ip) or
                          bootp.ciaddr not in ("0.0.0.0", args.nas_ip)):
            return
        reply_kind = 2 if kind == 1 else 5
        reply = (Ether(src=mac, dst="ff:ff:ff:ff:ff:ff")/
                 IP(src=args.host_ip, dst="255.255.255.255")/UDP(sport=67, dport=68)/
                 BOOTP(op=2, xid=bootp.xid, chaddr=bootp.chaddr, yiaddr=args.nas_ip,
                       siaddr=args.host_ip, file=b"startup.sh", flags=bootp.flags)/
                 DHCP(options=[("message-type", reply_kind), ("server_id", args.host_ip),
                               ("subnet_mask", "255.255.255.0"), ("lease_time", 3600),
                               ("tftp_server_name", args.host_ip.encode()),
                               ("boot-file-name", b"startup.sh"), "end"]))
        sendp(reply, iface=iface, verbose=False)
        print("DHCP OFFER sent" if reply_kind == 2 else "DHCP ACK sent", flush=True)

    sniffer = AsyncSniffer(iface=iface, filter="udp and src port 68 and dst port 67",
                           prn=respond, store=False, started_callback=ready.set)
    sniffer.start()
    try:
        if not ready.wait(5):
            raise RuntimeError("DHCP capture did not start")
        print("Ready. Start NAS recovery. Ctrl+C to stop immediately after rescue boot.", flush=True)
        end = time.monotonic() + args.seconds
        while time.monotonic() < end and sniffer.running:
            sendp(beacon, iface=iface, verbose=False)
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        if sniffer.running:
            sniffer.stop()
        print("Recovery responder stopped.", flush=True)

if __name__ == "__main__":
    main()
