# 06 — Root cause: first-boot SSH host key ordering

## Observation

The new OS booted, HTTP, SMB and rsync worked, but port 22 was closed and systemd listed ssh.service as failed. From the RAM rescue environment we mounted md0 read-only, saw no /etc/ssh/ssh_host_* files, and inspected the service and drop-in.

The base unit runs `/usr/sbin/sshd -t` as ExecStartPre. The original drop-in adds `/usr/bin/ssh-keygen -A` as another ExecStartPre. Because systemd appends list entries across drop-ins, the pre-check occurs before generation. The image intentionally ships without host keys. The first pre-check fails, so later generation does not occur.

The installed log showed repeated `sshd: no hostkeys available -- exiting.` and eventually `Start request repeated too quickly.`

## Minimal permanent fix

```ini
[Service]
ExecStartPre=
ExecStartPre=/usr/bin/ssh-keygen -A
ExecStartPre=/usr/sbin/sshd -t
```

The blank assignment resets the inherited list; generation runs before configuration validation. The change preserves validation. It does not share or hard-code host keys, weaken authentication, or bypass a bad config.

## Historical repair

The device was in isolated RAM recovery. The following illustrates the actions taken; run only after confirming the correct mounted installed OS and making backups. Do not blindly mount a different array or repeat on a working device. Commands assume /mnt/root contains the installed system.

```sh
umount /mnt/root
mount -t ext4 -o rw /dev/md0 /mnt/root
cp -a /mnt/root/etc/systemd/system/ssh.service.d/hostkeys.conf /mnt/root/etc/systemd/system/ssh.service.d/hostkeys.conf.bak
printf '[Service]\nExecStartPre=\nExecStartPre=/usr/bin/ssh-keygen -A\nExecStartPre=/usr/sbin/sshd -t\n' > /mnt/root/etc/systemd/system/ssh.service.d/hostkeys.conf
mount --bind /dev /mnt/root/dev
mount -t proc proc /mnt/root/proc
mount -t sysfs sysfs /mnt/root/sys
chroot /mnt/root /usr/bin/ssh-keygen -A
mkdir -p /mnt/root/run/sshd
chmod 755 /mnt/root/run/sshd
chroot /mnt/root /usr/sbin/sshd -t
sync
```

Check each exit status before continuing. Unmount /mnt/root/sys, /mnt/root/proc, /mnt/root/dev, then /mnt/root, in that order. Stop the host recovery responder and beacon before rebooting normally. Never force unmount a live filesystem or reboot with unflushed writes.

Result: RSA, ECDSA and ED25519 keys generated; sshd -t returned success. The new host fingerprint should be verified before trusting it in clients. Normal Debian boot succeeded, the root login worked, and systemctl --failed returned zero loaded units.

## Upstream correction

The same drop-in was edited in the Windows source clone and committed as `9372e7f` (Fix SSH host key generation order on first boot). A portable patch is included at [patches/0002-ssh-hostkeys-order.patch](../patches/0002-ssh-hostkeys-order.patch). The source working tree also had an unexplained modification in tools/make-release.sh; inspect it before pushing. The repaired running system was validated; a fresh-image install without pre-generated keys after rebuilding with the patch has not yet been performed. A regression test should confirm clean first boot and a reboot with persistent host keys.
