# Attribution and provenance

## Upstream work

| Project | Role | Reference |
|---|---|---|
| Dawid Szymański (sq6emm), GitHub frebergguru | Debian firmware integration, installer, release scripts, recovery image workflow, status web page | https://github.com/frebergguru/wdmycloud-gen1-debian |
| symops and contributors | LS1024A board port, Linux kernel, related rescue tooling | https://github.com/symops/MCG1-6.18 |
| Western Digital | Original hardware, firmware and barebox recovery mechanism | Device firmware; not redistributed here |
| Fox_exe and WD community | Prior art for recovery and alternative firmware | https://community.wd.com/t/clean-os-debian-openmediavault-and-other-firmwares/93714 |
| Debian, BusyBox, mdadm, Samba and other projects | Userspace, administrative tools and services | respective upstream projects |

Our historical build used repository revision `b6842e2`; the build output is marked `b6842e2-dirty` because of local changes. The upstream project's current public README and LICENSE were reviewed on 2026-12-26. The precise earlier snapshot may differ from current main.

Prior art also includes earlier Debian installations: https://github.com/abskmj/wd-mycloud-gen1 and https://github.com/Venture-Hound/MyCloud_Gen1_Debian_Stretch_Reflash. Do not frame this as the first Linux or Debian boot on the device. Our specific contribution is documented execution of the one-shot pipeline on our hardware with reproducible fault analysis.

## Independent project contributions

**Author and hardware validation:** [navidhalalzad](https://github.com/navidhalalzad).

- Unit-specific inventory and partition mapping; diagnosis of unstable live raw-device hashes.
- Offline backup plan, imaging and checksum verification; a private rescue ISO.
- Local Docker mirror workaround and MIRROR environment propagation.
- Actual deployment of the source-built release and verification of system/data partitions.
- Windows recovery experiments: Npcap/Scapy, Tftpd64 and MAC-filtered DHCP response with boot server and filename.
- Root-cause analysis and correction of SSH key-generation ordering; local source commit `9372e7f`.
- USB, NTFS, network, RAM, service and LED interface testing; documented limitations.
- Public report, reconstructed helper tools and regression-oriented test plan.

## Licensing boundaries

The upstream repository declares MIT for its scripts and configuration and GPL-2.0 for its kernel; its license notice names Dawid Szymański (sq6emm), 2026. Preserve upstream copyright and complete license texts when copying or distributing upstream material. This repository contains small patches and links rather than a full upstream tree or binary distribution. Obtain the upstream LICENSE in a fork and retain it unchanged.

The original documentation and tools are licensed under the MIT License by navidhalalzad. Do not mark OEM blobs, firmware, third-party packages or derived images as MIT solely because the build scripts are MIT.

Distributing a kernel, modules, recovery initramfs, Debian rootfs or a rescue ISO requires a separate component-by-component redistribution review, including applicable corresponding-source and notice obligations. This draft intentionally excludes these binaries. It is not a legal determination.

## Project License

Original documentation and tools: MIT License, Copyright (c) 2026 navidhalalzad. Upstream material retains its original copyright and applicable licenses. See LICENSE and LICENSE-UPSTREAM.
