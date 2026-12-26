# 02 — Backup engineering and offline rescue

## Live backup: why it was rejected

The initial Windows/PuTTY-based Python tools read device images over SSH, checked sizes and compared source/destination hashes. But the source was a live RAID and mounted ext3 root. The diagnostic of 20 December observed:

| Source | Bytes | Two successive source SHA256 reads |
|---|---:|---|
| /dev/md0 | 2047803392 | Equal |
| /dev/sda1 | 2047868928 | Different |
| /dev/sda2 | 2047868928 | Different |

A stable hash on md0 does not prove a consistent snapshot. The member hashes changed, so the live images were not certified. Repeated reads of a moving source are not a substitute for an offline snapshot. Configuration archives also may change and contain credentials.

We chose to shut the NAS down normally, remove its disk, attach it to a Linux rescue environment, identify it by physical model and geometry, avoid mounting/activating its filesystems, and image the static partitions.

## Offline backup inventory (21 December)

| Artifact | Bytes | Scope |
|---|---:|---|
| sdb1.img | 2047868928 | complete RAID member |
| sdb2.img | 2047868928 | complete RAID member |
| sdb3.img | 512753664 | swap |
| sdb5.img | 99614720 | kernel partition |
| sdb6.img | 100663296 | ramdisk partition |
| sdb7.img | 1048576 | boot script |
| sdb8.img | 2097152 | reserved boot-related partition |
| gpt-primary.bin | 17408 | first 34 sectors |
| gpt-backup.bin | 16896 | final 33 sectors |
| WDMyCloud-Rescue.iso | 1451425792 | private x86 rescue ISO |
| FINAL-REPORT.txt | 4352 | private report |
| SHA256-MANIFEST.txt | 728 | private manifest |

All 12 records in SHA256-ALL.txt verified successfully again in Windows. The ISO's boot structures were checked; actual boot and complete stock restoration from that ISO were not demonstrated. SystemRescue was used in the offline workflow. The custom ISO is not the ARM recovery image.

## Reproducing the offline approach

**Important:** verify the physical disk model, geometry, all mounts, swap and RAID consumers. Do not use the example device letters blindly. Do not hot-remove an active drive or run filesystem repair against the source. Prefer physically write-blocked access. For source drives with errors, use an appropriate imaging tool such as ddrescue, not repeated hash scans.

The original lab used the exact GPT ranges documented above. A reusable, read-only-source capture helper is provided at [tools/offline_backup.py](../tools/offline_backup.py). It is a reconstruction for this report, not a byte-for-byte copy of the original offline procedure. It insists on a read-only block device, matching geometry, no mounted or active child devices, and writes to a new local directory only. It separately verifies each image's source hash after the copy. It has not been run on the NAS or a real block device in this packaging session.

The helper intentionally omits the user data partition. If the contents matter, copy or image them independently before altering the device. System backups alone cannot recover user files from disk failure.

## Private backup retention

Keep the seven full partition images, GPT images, checksums, OEM configuration, rescue ISO, notes and logs encrypted or otherwise access-controlled, preferably on another physical device. Do not push them to GitHub. Stock images may expose passwords, SSH keys, serial numbers, deleted data and proprietary firmware. The original SPI flash was not backed up; no SPI flashing was done.

## Restoration

A restoration needs verified original images, an exact matching target/partition map, correct RAID metadata and a documented tested restore approach. This project did not perform a full return to WD firmware; do not label it "restore verified." The stock partition images in the installation staging directory cover boot partitions only, not the original system root.
