# 08 — Project checklist and outstanding work

## Completed on real hardware

- [x] Identify exact device generation, CPU, RAM and disk geometry.
- [x] Record partition map and original system status.
- [x] Diagnose inconsistent live imaging.
- [x] Create and verify offline system and GPT images.
- [x] Organize private backup and rescue artifacts; verify checksum manifest.
- [x] Build kernel, boot scripts, static tools, installer, rootfs and recovery image.
- [x] Resolve container registry, mirror and debootstrap failures.
- [x] Generate release and pass build checks; verify payload hashes after transfer.
- [x] Install from stock firmware through SSH, keeping data partition.
- [x] Boot Debian 13 from installed disk.
- [x] Establish Windows layer-2 capture, ARP, TFTP and DHCP recovery.
- [x] Boot RAM recovery, mount installed root for diagnosis.
- [x] Repair SSH host-key sequencing; commit local source change.
- [x] Verify normal SSH login, services, same-disk RAID state and data mount.
- [x] Test gigabit link, USB 3.0 raw read, NTFS read-only mount, exFAT module.
- [x] Identify grouped LED interface, input and watchdog device nodes.

## Not yet completed / not independently demonstrated

- [ ] Independent backup of user data (sda4) — existing system images deliberately exclude it.
- [ ] Safe SPI read-only backup and verification; never erase SPI for this experiment.
- [ ] Actual boot/restore verification of private rescue ISO and full OEM rollback.
- [ ] Resolve unexplained local tools/make-release.sh modification; pin source provenance.
- [ ] Rebuild fixed release; exercise first-boot SSH without host keys on a safe test target.
- [ ] Verify host key persistence, replace all default credentials, assess firewall and recovery closure.
- [ ] NTP/time synchronization on the intended network.
- [ ] Real exFAT mount, USB write tests on disposable media, LED visual confirmation.
- [ ] Reset button semantics/watchdog tests only with a controlled plan (avoid factory reset).
- [ ] Sustained CPU/memory, network transfer, SMB and rsync backup/restore, data integrity and thermal/stability tests.
- [x] Deploy Rynas 0.9.111 ARMv7 management stack to the reference NAS; start rynasd and rynas-web; confirm authenticated HTTPS dashboard access. See [11 — Rynas panel validation](11-rynas-panel-validation.md).
- [ ] Validate individual dashboard pages, authenticated API functions, background workers, resource usage and long-duration stability.
- [ ] Public repository author/license selection, review and publication; submit SSH patch upstream.
- [ ] Audit licensing and corresponding-source availability before publishing any firmware binaries.
- [ ] Experimental kernel 7.4 validation (not required for this report).

Do not reinstall a working device just to complete a checklist. Use separate media or another test unit for risky experiments. A successful normal boot and a successful recovery are distinct tests.
