# 05 — RAM recovery from Windows

## Setup and threat boundary

The normal Ubuntu VM was unavailable. We used Windows PowerShell, Python venv, Npcap, Scapy and Tftpd64. The NAS was on a dedicated Ethernet link. No public router, port-forward, or shared DHCP segment should be used: the rescue image offers unauthenticated root access, and a DHCP response on the wrong network can disrupt other systems.

The original lab used a dedicated direct Ethernet link between the Windows host and NAS. Exact IPv4 addresses, MAC address and local adapter identifiers are intentionally omitted. Substitute placeholders only after verifying the isolated test subnet, device MAC and adapter on the machine performing recovery.

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r tools/requirements.txt
python -c "from scapy.all import conf; print(conf.use_pcap); conf.ifaces.show()"
```

Install Npcap from its official distribution if Scapy reports no layer-2 packet capture. In the actual lab, installing a working pcap provider changed PCAP False to True. An ARP request on the dedicated adapter returned the NAS MAC. If Python outside the venv cannot import Scapy, invoke the venv's python.exe explicitly.

## Boot protocol

Barebox recognizes a targeted Ethernet frame with IP broadcast destination, ICMP echo request and payload `WD-ICMP-BEACON` during its early boot window. It then requests network configuration via DHCP and fetches `startup.sh`, which loads `recovery` over TFTP.

Set Tftpd64's TFTP root to a folder containing exactly the upstream release's `startup.sh` (340 bytes) and `recovery` (7,568,774 bytes). Bind TFTP to the dedicated adapter's verified address. Disable its DHCP service if using our Scapy responder. Do not expose TFTP or its write options beyond the isolated link. The local TFTP read test returned the complete startup script; a test on the local host alone does not establish that the NAS can reach it.

## Failure analysis

Packet capture showed DHCP Discover and Request repeating during recovery. The original GUI-based DHCP configuration was insufficient to complete this boot sequence. A target-aware Scapy responder supplied OFFER and ACK using the same client transaction ID and MAC, offered the NAS address, set BOOTP siaddr to the Windows/TFTP server, supplied the boot filename and used DHCP server identity, mask and lease information. The actual trace showed OFFER/ACK emitted and the recovery transfer followed.

This evidences a working workaround, not a general claim that Tftpd64 DHCP is defective. A GUI log repeatedly reporting another unbound adapter was unrelated to the successful local TFTP read.

## Reconstructed public utility

```powershell
python tools/windows_recovery.py --interface "Ethernet 4" --host-ip 192.168.50.50 --nas-ip 192.168.50.20 --nas-mac 02:00:00:00:00:20
```

The shown MAC is a **placeholder**, replace it with the NAS's verified MAC. Default mode is dry-run. Add `--send --isolated-link` only when the physical link is dedicated and the TFTP server is ready; this helper provides DHCP responses and beacon, not TFTP. It defaults to a bounded 120-second window. This public script is reconstructed from the tested separate commands; it has not itself been tested on hardware, or with a live DHCP service in this packaging session.

Power-cycle only after an orderly shutdown when possible; avoid repeated abrupt power loss. Stop beacon and DHCP responder immediately after the rescue shell is available to prevent retriggering recovery. Stop the GUI's DHCP/TFTP services after use. Remove only any specific temporary firewall rules you created for this experiment, after reviewing them.

## Confirm recovery boot

In this session a root rescue shell was reached over telnet. `uname -a` showed 6.18.66 with the recovery build ID; /proc/cmdline had root=/dev/ram0 and rootfstype=ramfs. md0 was active [UU] and the eight SATA partitions were visible. No installed root was initially mounted.

The recovery initramfs can assemble RAID and may update metadata. Treat the environment as capable of writing to disk. To inspect the installed OS without journal replay:

```sh
mkdir -p /mnt/root
mount -t ext4 -o ro,noload /dev/md0 /mnt/root
cat /mnt/root/etc/os-release
```

Only after diagnosis did we remount the root read/write for the specific authorized SSH repair. Never use unauthenticated recovery telnet on a shared or public network.
