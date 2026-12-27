#!/usr/bin/env python3
"""Read-only, bounded external NAS reachability monitor for Linux."""
# SPDX-License-Identifier: MIT
import argparse
import collections
import datetime as dt
import errno
import fcntl
import ipaddress
import math
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import threading
import time


def utc_now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def ping_probe(host, timeout):
    if not shutil.which("ping"):
        return "UNAVAILABLE"
    try:
        p = subprocess.run(
            ["ping", "-n", "-c", "1", "-W", str(math.ceil(timeout)), host],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            timeout=timeout + 2, check=False,
        )
        return {0: "OK", 1: "NO_REPLY"}.get(p.returncode, "ERROR")
    except subprocess.TimeoutExpired:
        return "NO_REPLY"
    except OSError:
        return "ERROR"


def tcp_probe(host, port, timeout):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return "OPEN"
    except (TimeoutError, socket.timeout):
        return "TIMEOUT"
    except ConnectionRefusedError:
        return "REFUSED"
    except OSError as exc:
        if exc.errno in (errno.ENETUNREACH, errno.EHOSTUNREACH, errno.ENETDOWN):
            return "UNREACHABLE"
        return "ERROR_" + str(exc.errno)


def classify(icmp, tcp):
    if tcp == "OPEN":
        return "ONLINE" if icmp == "OK" else "SERVICE_REACHABLE"
    if icmp == "OK" or tcp == "REFUSED":
        return "DEGRADED"
    if icmp == "NO_REPLY" and tcp in ("TIMEOUT", "UNREACHABLE"):
        return "UNREACHABLE"
    if tcp in ("TIMEOUT", "UNREACHABLE"):
        return "TCP_UNREACHABLE"
    return "UNKNOWN"


def ip_literal(value):
    try:
        return str(ipaddress.ip_address(value))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use a literal IPv4 or IPv6 address") from exc


def positive(value):
    try:
        number = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Expected a positive number") from exc
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError("Expected a finite positive number")
    return number


def port_number(value):
    port = int(value)
    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError("Port must be 1..65535")
    return port


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", required=True, type=ip_literal)
    parser.add_argument("--gateway", type=ip_literal,
                        help="Optional reachable reference IP; not a traceroute")
    parser.add_argument("--port", type=port_number, default=22)
    parser.add_argument("--interval", type=positive, default=30)
    parser.add_argument("--timeout", type=positive, default=2)
    parser.add_argument("--duration-hours", type=positive, default=24)
    parser.add_argument("--log", type=Path, default=Path("nas-stability.txt"))
    args = parser.parse_args()
    if args.interval < 1:
        parser.error("--interval must be at least one second")
    args.log = args.log.expanduser()
    args.log.parent.mkdir(parents=True, exist_ok=True)
    stop = threading.Event()

    def request_stop(_signum, _frame):
        stop.set()

    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)
    counts = collections.Counter()
    start = time.monotonic()
    deadline = start + args.duration_hours * 3600
    last_sample = None
    with args.log.open("a", encoding="utf-8", buffering=1) as log:
        try:
            fcntl.flock(log, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.exit(2, "Another monitor is using the same log file.\n")

        def emit(message):
            log.write(f"{utc_now()} {message}\n")
            log.flush()

        emit(f"START host={args.host} port={args.port} gateway={args.gateway or 'NONE'} "
             f"interval_s={args.interval:g} timeout_s={args.timeout:g} "
             f"duration_h={args.duration_hours:g} pid={os.getpid()}")
        try:
            while not stop.is_set() and time.monotonic() < deadline:
                sample_start = time.monotonic()
                if last_sample is not None and sample_start - last_sample > args.interval * 1.5:
                    emit(f"GAP sample_spacing_s={sample_start-last_sample:.1f}")
                last_sample = sample_start
                icmp = ping_probe(args.host, args.timeout)
                tcp = tcp_probe(args.host, args.port, args.timeout)
                gw = ping_probe(args.gateway, args.timeout) if args.gateway else "NOT_TESTED"
                state = classify(icmp, tcp)
                counts[state] += 1
                emit(f"SAMPLE state={state} icmp={icmp} tcp={tcp} gateway={gw} "
                     f"elapsed_s={sample_start-start:.1f}")
                remaining = min(args.interval - (time.monotonic()-sample_start),
                                deadline - time.monotonic())
                if remaining > 0:
                    stop.wait(remaining)
        except Exception as exc:
            emit(f"ERROR type={type(exc).__name__}")
            raise
        finally:
            reason = "SIGNAL" if stop.is_set() else (
                "COMPLETED" if time.monotonic() >= deadline else "ERROR")
            totals = " ".join(f"{key}={value}" for key, value in sorted(counts.items()))
            emit(f"END reason={reason} elapsed_s={time.monotonic()-start:.1f} "
                 f"samples={sum(counts.values())} {totals}".rstrip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
