# Hardware Validation Project Status

**Last updated:** 2026-12-30  
**Device:** WD My Cloud Gen1, single-bay (2013)  
**Platform:** Debian GNU/Linux 13.8 (trixie), armhf  
**Kernel:** Linux 6.18.66  
**Reference RAM:** approximately 227 MiB usable

## Purpose

This repository is the independent evidence record for the WD My Cloud Gen1 Debian 13 deployment. It records hardware inventory, offline backup work, firmware installation, network recovery, first-boot SSH repair and real-device validation.

It does not own the firmware build system or the Rynas application source. Those remain in their respective repositories:

- Firmware: https://github.com/navidhalalzad/wdmycloud-gen1-debian
- Rynas application: https://github.com/navidhalalzad/rynas-legacy

## Demonstrated Results

- WD My Cloud Gen1 hardware and original partition layout inventoried.
- Offline images of the system/boot partitions and GPT metadata created and checksum-verified.
- Debian 13.8 armhf with Linux 6.18.66 installed and booted on the reference device.
- Network recovery from Windows using the Barebox beacon, DHCP and TFTP workflow demonstrated.
- First-boot SSH host-key ordering issue diagnosed and repaired on the running system.
- SSH, HTTP status page, SMB and rsync service availability observed.
- Network configuration persisted across a controlled reboot; the earlier intermittent outage cause remains unresolved.
- Rynas 0.9.111 ARMv7 hard-float package installed; rynasd and rynas-web started; authenticated HTTPS dashboard access on port 8443 confirmed.

## Rynas Integration Evidence

See [11 — Rynas panel validation](11-rynas-panel-validation.md). The Rynas result is an initial application deployment and dashboard test. It does not imply that every Rynas feature, worker, optional application, resource target or long-duration stability requirement has passed.

## Open Work

- Independent backup of user data partition sda4.
- Safe SPI read-only backup and verification, if technically accessible.
- Actual boot/restore verification of the private rescue ISO and full OEM rollback.
- Rebuild and fresh-image validation of the SSH host-key ordering fix.
- Run a clean firmware build with unique root/Samba credentials, inspect the generated image and validate first boot/credential rotation on a separate test target. The shared-default credential fix has been merged; full image validation remains pending.
- Complete NTP, exFAT, USB write-on-disposable-media and peripheral tests.
- Run sustained CPU/memory, network transfer, SMB and rsync backup/restore, data-integrity and thermal/stability tests.
- Validate individual Rynas dashboard pages, authenticated APIs, workers and resource use.
- Complete source provenance, licensing and publication review before distributing firmware binaries.

## Safety and Privacy

- This report is specific to the original single-bay Gen1; do not generalize it to Gen2, EX2 Ultra or other models.
- The system RAID1 members are partitions on one physical disk, not independent disk redundancy.
- Keep private disk images, user data, rescue media, credentials, host keys, MAC addresses, serial numbers and site-specific network details outside this public repository.
- A RAM recovery boot is not proof that all recovery commands are read-only.
- Do not reinstall a working device solely to close a documentation checklist. Use separate media or another test unit for risky experiments.
