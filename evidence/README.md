# Evidence index

These files contain compact, deliberately sanitized summaries of actual terminal outputs, not full raw logs. Dates reflect the operator's project chronology (20–26 December 2026). The installed NAS had an unsynchronized clock displaying April 13, and recovery initially displayed January 1; therefore use the host chronology for event ordering, not the NAS wall clock. No MAC, disk serial, UUID, personal account path, SSH fingerprint, or private stock hash is included here.

| Evidence | Observed |
|---|---|
| Windows diagnostic, 20 Dec | md0 hash stable twice; both member hashes changed between passes |
| Rescue host and checksums, 21 Dec | external/offline disk imaging; seven partitions, GPT, ISO and report verification |
| Ubuntu Docker build, 21–22 Dec | registry 403; compiler available; debootstrap mirror changed; build/release/check successful |
| Windows release transfer, 22 and 26 Dec | eight SHA256 payload checks OK on Windows and NAS |
| Stock SSH installation, 26 Dec | model=sq checked, checksums OK, kernel/installer/boot script written, reboot |
| Status API | Debian 13 and 6.18.66 running, ssh.service failed |
| Scapy recovery | PCAP True, ARP reply, DHCP discover/request and OFFER/ACK, RAM shell available |
| Rescue journal | no hostkeys available — exiting; hostkeys drop-in corrected |
| Normal boot | ssh active, zero failed units, md0 [UU], data ext4 mounted, seven core services active |
| USB | SuperSpeed, USB 5 Gbit/s negotiated, 55.1 MB/s raw read, ntfs3 mount successful |
| LEDs | individual writes EBUSY, RGB group accepted changes |

See [build-artifacts.csv](build-artifacts.csv) and [hardware-results.csv](hardware-results.csv) for structured measurements. Public excerpts are evidence summaries, not a substitute for retaining the private original console transcripts.
