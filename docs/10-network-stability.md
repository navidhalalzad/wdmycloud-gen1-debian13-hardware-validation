# Network reliability and post-reboot validation

**Validation date:** 2026-12-27
**Hardware:** WD My Cloud Gen 1, single-bay
**Software:** Debian 13.8 (armhf), Linux 6.18.66
**Validation by:** navidhalalzad

## Observed symptoms

After moving the device from an isolated recovery connection to a routed storage VLAN, SSH, HTTP and SMB timed out from the management network. The router could reach the NAS on its local subnet. A later intermittent loss of connectivity required a manual power cycle. The complete cause of that intermittent outage has not yet been established.

## Diagnosis

- Local ARP and ICMP from the storage gateway succeeded with no packet loss in the sampled test.
- ICMP sourced from another subnet failed. SSH from the local gateway succeeded.
- The NAS had its expected IPv4 address, but the routing table only contained the directly connected subnet. A route lookup for a management host returned `Network is unreachable`.
- The interface configuration selected DHCP; the router did not have a DHCP server configured on the storage VLAN. An active DHCP client was also observed. This does not rule out other DHCP servers.
- Adding the correct default route immediately restored management connectivity.
- DNS was empty initially; after configuring the gateway as resolver, DNS queries still failed until a narrowly scoped input firewall rule was added on the router.
- The preceding boot's sampled kernel log showed successful PFE initialization and Gigabit Ethernet link-up; it did not establish the absence of an intermittent driver failure.

## Changes applied

1. Preserved the original network configuration as `/etc/network/interfaces.pre-static`.
2. Replaced the DHCP interface stanza with static IPv4 configuration using the existing administrative address and routed storage gateway. The address must be reserved/excluded from other DHCP assignments.
3. Configured the router as the DNS resolver in `/etc/resolv.conf`.
4. On the site router, allowed DNS requests only from the NAS address on the storage VLAN to the gateway address, on UDP and TCP port 53. Rules were inserted before the final input-chain drop. No inter-VLAN firewall was disabled.
5. Restarted chrony after restoring DNS. Its existing pool configuration resolved and synchronized without changing its server list.
6. Performed a controlled reboot when no critical operation was active.

Network configuration template (replace every placeholder with the site's actual values; do not copy this template verbatim):

```text
auto lo
iface lo inet loopback

auto eth0
iface eth0 inet static
    address <NAS_IPV4>
    netmask <NETMASK>
    gateway <STORAGE_GATEWAY>
```

The real addresses, hardware identifiers and router configuration are intentionally omitted from this public report.

## Verified after reboot

| Check | Observed result |
|---|---|
| Boot | Successful; reported total startup time 35.905 seconds |
| IPv4 address | Retained |
| Default route | Retained via the storage gateway |
| DNS resolver | Retained |
| DHCP client | Not running |
| SSH from management network | Successful |
| networking, ssh, smbd, rsync, chrony | All active |
| Failed systemd units | 0 |
| NTP | Synchronized; leap status Normal |
| Root array | md0, RAID1, [UU] (two partitions of one physical disk, not disk-failure redundancy) |
| Shutdown | Journal reached reboot.target and systemd-shutdown synced filesystems before the journal stopped |

The initial reboot command printed a system scope bus connection error, followed by SSH disconnection. Post-reboot evidence confirmed a new boot, the shutdown sequence, and restored services.

## Open findings

- Intermittent network loss: static configuration has been validated across a reboot, but a full 24-hour external monitoring run has not yet been completed. Do not claim the intermittent outage is fixed until evidence supports it.
- The system bus socket was absent in the sampled running system, although PID 1 was systemd and `systemctl is-system-running` returned `running`. The relationship to the reboot error is not established.
- The LS1024A watchdog reported `Failed to set watchdog hardware timeout to 10min: Invalid argument` during shutdown. Reboot nevertheless completed. No watchdog settings were changed.
- No usable RTC was observed in the earlier hardware inventory. Large initial time corrections were seen in the boot journal; chrony corrected the clock automatically after DNS became available.

## External stability test

Run the monitor from a different, always-on Linux host with authorized network access to the NAS. Monitoring on the NAS itself cannot independently record a total device/network failure. A typical interval is 30 seconds; duration 24 hours.

```bash
python3 tools/linux_stability_monitor.py \
    --host 192.0.2.20 --gateway 192.0.2.1 \
    --port 22 --interval 30 --duration-hours 24 \
    --log "$HOME/nas-stability.txt"
```

The addresses above are documentation examples, not real targets. Replace them with reachable addresses. The optional gateway probe provides a network reference, but cannot prove the location of a failure.

Requirements: Linux, Python 3 and optionally an ordinary `ping` command (usually iputils-ping). No pip dependencies, root privileges or NAS login are required. The monitor opens a TCP connection and immediately closes it; it does not authenticate, access files, or change either device. SSH may log these pre-authentication connections.

Log semantics:

- `ONLINE`: ICMP and TCP connection succeeded.
- `SERVICE_REACHABLE`: TCP succeeded; ICMP was not confirmed.
- `DEGRADED`: ICMP succeeded or TCP was refused, but the tested port did not accept a connection.
- `UNREACHABLE`: no ICMP response and TCP timed out or reported an unreachable route.
- `TCP_UNREACHABLE`: TCP failed and ICMP did not supply a conclusive result.
- `UNKNOWN`: probe results were inconclusive for other reasons.
- `GAP`: sampling was delayed.
- `START` / `END`: bound a monitoring session; the final summary includes the sample count and state counts.

A successful TCP handshake is not evidence that login, SMB transfers or application-level operations succeeded. A failed probe may be caused by the monitoring host, routing, firewall or NAS. A missing END record indicates an interrupted run. The monitor must remain running on the independent host; its own outages prevent observation.

**24-hour test result:** Pending. Record the date, observation duration, sample count, gaps, outage periods and final summary after running the monitor. Do not publish raw logs containing site-specific addresses or identifiers.

Local software tests use Python's standard library:

```bash
python3 -m unittest discover -s tests -p test_linux_stability_monitor.py -v
```
