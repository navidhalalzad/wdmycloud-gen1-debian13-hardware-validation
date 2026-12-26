# 01 — Hardware discovery

## Observed device

| Field | Observation |
|---|---|
| Product | Western Digital My Cloud Gen 1, single bay (2013) |
| Stock model flag | model=sq |
| System-on-chip | Freescale LS1024A / Mindspeed Comcerto 2000 |
| CPU | 2 Cortex-A9 cores, ARMv7, 650 MHz platform specification |
| Memory | 256 MB nominal; 227 MiB usable after migration |
| Bootloader | barebox 2011.06.0 |
| Stock OS | WD 04.06.00-111, Debian 7, kernel 3.2.26 |
| Disk | WDC WD20EFRX-68EUZN0, 2 TB, SATA |
| Geometry | 2,000,398,934,016 bytes, 3,907,029,168 logical sectors, 512/4096 B logical/physical |
| Network | 1 Gbit/s Ethernet, Broadcom BCM54612E PHY |
| USB | xHCI USB 3.0 |
| SPI | 512 KiB MTD exposed by new kernel; not imaged in this session |

## Original GPT map (512-byte sectors)

The drive appeared as `/dev/sda` inside the NAS and `/dev/sdb` in the offline rescue session. These names are observations, never a portable disk-selection rule.

| Partition | Start | End (inclusive) | Size (KiB) | Role |
|---|---:|---:|---:|---|
| 3 | 30720 | 1032191 | 500736 | swap |
| 1 | 1032192 | 5031935 | 1999872 | RAID member |
| 2 | 5031936 | 9031679 | 1999872 | RAID member |
| 5 | 9031680 | 9226239 | 97280 | kernel |
| 6 | 9226240 | 9422847 | 98304 | ramdisk |
| 7 | 9422848 | 9424895 | 1024 | boot environment/script |
| 8 | 9424896 | 9428991 | 2048 | reserved boot-related partition |
| 4 | 9428992 | 3907028991 | 1948800000 | user data (ext4) |

The two members hold an active 0.90 RAID1 array, `md0`, of 1,999,808 KiB (2,047,803,392 bytes). They are not separate physical disks. A failure of this disk can lose both members.

## Read-only inventory on the original NAS

```sh
cat /proc/cmdline
uname -a
cat /etc/version
cat /proc/mdstat
cat /proc/partitions
parted -s /dev/sda unit s print
blockdev --getsize64 /dev/sda
blockdev --getss /dev/sda
df -h /DataVolume
```

On a modern Linux rescue host, `lsblk -o NAME,SIZE,MODEL,TRAN,TYPE,FSTYPE,MOUNTPOINTS` and `findmnt` help identify the correct disk. Record device identity privately, not in public logs.
