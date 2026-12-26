# Fix first-boot SSH host key generation order

Thanks for the Debian 13 firmware project and the underlying kernel port.

I built the firmware from revision b6842e2 and exercised the one-shot installation on a real single-bay WD My Cloud Gen 1. The new Linux 6.18.66 / Debian 13 system booted, and HTTP and SMB were available, but ssh.service failed.

The root filesystem intentionally has no host keys. The default service's pre-start validation runs before the additional ssh-keygen command supplied in the drop-in. The journal repeatedly reported that sshd had no host keys and eventually hit the service restart limit.

This change resets the ExecStartPre list, runs ssh-keygen -A first, then retains sshd -t validation. I repaired the installed root from RAM network recovery, generated unique host keys, validated the config, rebooted normally and confirmed SSH login and no failed units. The same change is in my local source commit 9372e7f.

A rebuilt image's clean first boot without keys still needs a regression run; this report does not imply that regression has already been performed. No default credentials or device identifiers are included.

Independent hardware validation: navidhalalzad.
