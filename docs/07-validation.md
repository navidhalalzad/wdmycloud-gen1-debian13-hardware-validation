# 07 — Real hardware validation

## Installed system

Captured after normal boot and SSH repair:

```text
Debian GNU/Linux 13.8 (trixie)
Linux wdmycloud 6.18.66 ... armv7l GNU/Linux
ssh.service: active
0 loaded units listed (systemctl --failed)
md0 : active raid1 sda2[1] sda1[0]
      1999808 blocks [2/2] [UU]
```

| Test | Result | Interpretation |
|---|---|---|
| CPU | ARMv7, 2 cores online | CPU enumerated |
| Memory | 227 MiB total, 58–59 MiB used, 167–168 MiB available | Idle snapshot, not load/stress test |
| Swap | 488 MiB, ~1.2 MiB used | swap enabled |
| System ext4 | 1.9 GiB, ~451 MiB used, ~1.3 GiB available | boot from md0 confirmed |
| Data ext4 | 1.8 TiB, 856 GiB used, 937 GiB available | unchanged usage before/after; not a file-by-file audit |
| SSH | actual root login | repaired |
| HTTP | status page API | reachable |
| SMB | Windows net use authenticated | share access; comprehensive write integrity not tested |
| rsync | daemon banner 32.0, backup module listed | service available; actual backup/restore not tested |
| Firewall | nftables active | rules not independently penetration tested |
| Chrony | daemon active, not synchronized | isolated LAN/no NTP sync |
| SMART | smartmontools active | a service status, not a guarantee of disk health |
| Ethernet | 1000 Mbps/full, sampled RX/TX errors=0 | link quality, not throughput benchmark |
| USB | USB SanDisk 3.2 Gen1 enumerated at 5000 Mbps | xHCI/USB3 path works |
| USB raw read | 512 MiB / 9.74455 s = 55.1 MB/s | one flash-drive sequential read test |
| NTFS | ntfs3 read-only mount, directory listing | read support verified; write not tested |
| exFAT | exfat.ko loaded | mount not tested |
| LEDs | multicolor RGB control accepted seven combinations | physical colors not confirmed in saved evidence |
| Reset | gpio-keys-polled, event0 present | button actions not tested |
| Watchdog | /dev/watchdog and /dev/watchdog0 present | activation and timeout not tested |
| RTC/thermal | sysfs classes empty | no usable sensors observed; not proof hardware absent |

The internal WD Red disk is old; retain independent backup copies. Do not use this one disk as the only archive of important data. The array's two members are on the same disk.

## Rynas management panel (2026-12-29)

The Rynas 0.9.111 ARMv7 hard-float management stack was subsequently deployed to this Debian reference system. The `rynasd` and `rynas-web` services started, HTTPS access on port 8443 succeeded, authentication succeeded and the dashboard loaded. This is application-level deployment evidence and is documented separately in [11 — Rynas panel validation](11-rynas-panel-validation.md). It does not imply that every Rynas feature, worker or optional application has been validated on this device.

## USB filesystem lesson

USB storage was recognized as a removable device and enumerated as a 28.7 GiB disk with one NTFS partition. Generic mount tried the `ntfs` name and failed, but the kernel provided `ntfs3.ko`. Explicit read-only mount succeeded:

```sh
# Substitute the verified removable USB partition, not the NAS HDD.
mount -t ntfs3 -o ro /dev/sdb1 /mnt/usb-test
df -hT /mnt/usb-test
ls -lah /mnt/usb-test
umount /mnt/usb-test
```

Actual non-writing USB throughput test used `dd if=/dev/sdb of=/dev/null bs=4M count=128 iflag=direct status=progress`. Always verify that the input device is the USB test disk. No formatting was performed. exFAT was loaded with `modprobe exfat`; the actual mount remains unverified.

## LEDs and other peripherals

Individual RGB channels returned Device or resource busy because they are grouped by the multicolor driver. The LED group `/sys/class/leds/rgb:status` exposed `multi_index=red green blue`, `max_brightness=1`. Setting multi_intensity and group brightness accepted the seven nonzero color combinations. GPIO debug showed reset input and status LED outputs; raw GPIO was not forced.

Observed warning/error messages included an early USB3 PHY deferred probe (-517), a dummy0 to eth0 rename collision, and the same-disk RAID warning. USB3 and Ethernet initialized normally afterward. A prior unclean journal was replaced by journald. Monitor remaining warnings during stability tests; do not erase or hide them.
