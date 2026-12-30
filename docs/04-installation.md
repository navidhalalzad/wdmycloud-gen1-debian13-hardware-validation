# 04 — Installation and first boot

Deployment used the internal HDD still installed in the NAS, via its stock SSH service. The earlier offline backup had required removing the disk, but the firmware installation and subsequent network recovery did not.

## Preflight

- Verify the unit's own model flag `model=sq`, all eight expected partitions, an active md0 array, mounted /DataVolume, and sufficient space.
- Keep offline system backups **and** external backups of important user files. Verify power and network stability.
- Keep the NAS isolated from untrusted networks (legacy SSH, unauthenticated recovery services).
- Prepare the recovery path before flash.
- On the stock server, SSH initially needed the legacy ssh-rsa host-key algorithm. Apply this exception only to the specific known device and confirm its host key; never disable host verification globally.

Windows OpenSSH scp supported legacy SCP mode (`-O`). Use placeholders for the dedicated recovery link; the original lab addresses are intentionally omitted from this public report:

```powershell
$Nas = "<NAS_IPV4>"
$Release = "C:\path\to\Debian13"
ssh -o HostKeyAlgorithms=+ssh-rsa root@$Nas "mkdir -p /DataVolume/wdmycloud-release"
scp -O -o HostKeyAlgorithms=+ssh-rsa -r "$Release\*" "root@${Nas}:/DataVolume/wdmycloud-release/"
ssh -o HostKeyAlgorithms=+ssh-rsa root@$Nas "cd /DataVolume/wdmycloud-release && sha256sum -c SHA256SUMS"
```

The eight checksum entries verified. The release manifest did not cover all helper scripts; inspect trusted installer source before running it.

## Actual write path

The upstream installation tool was run as root only after preflight:

```sh
cd /DataVolume/wdmycloud-release
/bin/bash install.sh
```

**Destructive to stock OS:** this is a historical procedure, not a recommendation to rerun it on a working NAS. It writes kernel, installer and boot environment to partitions 5, 6, 7, stages the rootfs on data, saves portions of the original boot partitions and reboots. The installer writes the new filesystem to md0, installs the final boot script and reboots again. No reformatting of sda4 took place. Partition 8 was backed up; not directly changed by the script. No SPI flash was written.

On initial Debian boot HTTP/80 and SMB/445 became available. The status API reported Debian 13, Linux 6.18.66, no SSH, and unsynchronized time. Windows SMB authentication to the shares succeeded. The installation was complete enough to boot its new kernel and root filesystem, but failed its manageability requirement because SSH did not start.

See [Windows recovery](05-network-recovery.md) and [SSH fix](06-ssh-fix.md).
