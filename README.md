# WD My Cloud Gen 1 — Debian 13 hardware validation

> [!NOTE]
> **Rynas integration milestone:** Rynas 0.9.111 has been built for ARMv7 hard-float and its daemon and web service have been started on this reference NAS. An authenticated HTTPS dashboard session was confirmed. Comprehensive feature and resource validation remains in progress; see [11 — Rynas panel validation](docs/11-rynas-panel-validation.md).


**Independent deployment, recovery and hardware-validation report** | 20–26 December 2026

**Project author and hardware validation:** [navidhalalzad](https://github.com/navidhalalzad)

A real single-bay WD My Cloud Gen 1 was migrated from the original WD firmware to Debian 13 (armhf), with Linux 6.18.66. This repository documents the complete lab journey: hardware inventory, failed live-backup attempts, offline imaging, firmware build, automatic installer, network rescue from Windows, repair of first-boot SSH and hardware validation.

This is **not a new kernel port** or a claim that we invented Debian on WD My Cloud. It is an independent, reproducible field report and contribution to an existing project. The upstream README described the author's manually installed system as working and the one-shot installer as not yet exercised on hardware. Our logs demonstrate a successful end-to-end installation using that pipeline on our unit, followed by recovery and an SSH fix. We cannot establish worldwide priority.

## Results

| Item | Observed result |
|---|---|
| Device | WD My Cloud Gen 1, single bay, model=sq |
| OS | Debian GNU/Linux 13.8 (trixie), armhf |
| Kernel | Linux 6.18.66, two ARMv7 cores |
| RAM | 227 MiB usable; 58–59 MiB used at idle snapshot |
| Internal disk | WD Red 2 TB; 856 GiB data retained after migration |
| System array | md0, RAID1 across two partitions on one physical disk, [UU] |
| Boot from disk | Successful |
| SSH | Failed first boot; diagnosed and fixed; login confirmed |
| Services | SSH, Samba, rsync, chrony, nftables, SMART and status page active; no failed systemd units |\n| Rynas panel | Rynas 0.9.111 armhf package installed; daemon and web service running; authenticated HTTPS dashboard confirmed |
| Network | 1 Gbit/s full duplex; zero RX/TX errors in sampled counters |
| USB | USB 3.0 at 5 Gbit/s negotiated; sequential raw read 55.1 MB/s |
| NTFS | Explicit ntfs3 read-only mount succeeded |
| exFAT | Module loaded; filesystem mount not yet tested |
| Recovery | Windows DHCP/TFTP and ICMP beacon workflow recovered a shell from RAM |

## Start here

1. [Hardware inventory and GPT layout](docs/01-hardware.md)
2. [Backup, live-hash mismatch and offline rescue](docs/02-backup.md)
3. [Build process and connectivity fixes](docs/03-build.md)
4. [Installation and first boot](docs/04-installation.md)
5. [Windows network recovery](docs/05-network-recovery.md)
6. [SSH root cause, repair and upstream patch](docs/06-ssh-fix.md)
7. [Hardware and service validation](docs/07-validation.md)
8. [Checklist, remaining work and limitations](docs/08-checklist.md)
9. [Public-release and publication procedure](docs/09-publication.md)
10. [Evidence notes](evidence/README.md)
11. [Historical backup source (redacted)](historical-tools/README.md) · [Public tools](tools/README.md)

## Credits and upstream

- **navidhalalzad** — independent hardware validation, backup and recovery investigation, deployment, SSH repair and documentation.

- **Dawid Szymański (sq6emm)** — original [frebergguru/wdmycloud-gen1-debian](https://github.com/frebergguru/wdmycloud-gen1-debian) firmware build and integration, starting revision `b6842e2`. Original scripts/configuration are MIT-licensed; see upstream [LICENSE](https://github.com/frebergguru/wdmycloud-gen1-debian/blob/main/LICENSE).
- **symops** and kernel contributors — [MCG1-6.18](https://github.com/symops/MCG1-6.18) board/kernel port.
- **Fox_exe and the WD community** — prior research on WD firmware and stock barebox recovery procedures.
- Debian, Linux, BusyBox, mdadm, Samba, Scapy, SystemRescue and other upstream maintainers.

See [ATTRIBUTION.md](ATTRIBUTION.md) for what belongs to this project, licensing boundaries and prior art.

## Safety and scope

This report is for the original **single-bay Gen 1**, not Gen 2, EX2 Ultra or other models. Firmware installation overwrites the original system array and boot partitions. Recoveries may modify RAID metadata; do not assume RAM boot means zero disk writes. Keep separate verified backups of all needed files, not just system partitions. A RAID1 on a single disk is not disk redundancy. A successful install on one unit is not a universal compatibility guarantee.

No device-specific stock images, credentials, private configuration, raw logs or firmware binaries are distributed here. The included reconstructed helpers have safe defaults and require review; they are not represented as the exact scripts previously run.
