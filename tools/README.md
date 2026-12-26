# Public tools

These helpers are **new public reconstructions** of the lab procedures, parameterized to avoid exposing the actual MAC, host keys and other secrets. Hardware execution of the reconstructed helpers is pending. Actual successful recovery used a separate ICMP beacon script, Scapy DHCP commands and Tftpd64.

- windows_recovery.py — dry-run by default; MAC-filtered DHCP replies and ICMP beacon. External TFTP service required.
- offline_backup.py — dry-run by default; exact specimen geometry, read-only source checks, no active consumers, private output, independent hash verification. Linux only, not a restore tool. Read [backup guide](../docs/02-backup.md).

Example offline workflow after confirming physical identity and arranging read-only access:

```sh
python3 tools/offline_backup.py --device /dev/sdX --output /mnt/another-drive/private-backup
```

Replace the placeholder device path; review all checks. Explicit `--capture --confirm-offline` enables capture. This does not include partition 4, or SPI. Keep results private.

Original live Python helpers (wdmycloud_backup.py and wdmycloud_diagnostic.py) were reviewed during report preparation and are included only as inert, sanitized [historical text](../historical-tools/README.md), not usable recovery utilities: they were tailored to the private device, can collect sensitive configuration, and the original backup flow could not certify live changing RAID contents. The original source and full logs remain in the private project. The new offline approach reflects the lesson learned. Do not copy the original stock backups into this repository.
