# 03 — Building the firmware

Historical build host: Ubuntu 24.04 x86_64 in VMware, with Docker. The firmware target is ARM hard-float, not the x86 build host. The baseline was upstream commit `b6842e2`; local build marked dirty. Kernel port: symops/MCG1-6.18; kernel release 6.18.66. The original experimental 7.4 branch was not used.

## Reproducibility

```sh
git clone https://github.com/frebergguru/wdmycloud-gen1-debian.git
cd wdmycloud-gen1-debian
git checkout b6842e2
```

Use the upstream BUILDING.md and Dockerfile. The container used Debian trixie, GCC 14.2.0 and arm-linux-gnueabihf-gcc, debootstrap 1.0.141. ARM binfmt registration is necessary on the host for the second-stage chroot; verify it is available before beginning. The precise package versions/digests used in the original build are not fully locked, so repeat builds need not be byte-identical.

## Incident 1: Docker Hub returned 403

IPv4 access to registry-1.docker.io and auth.docker.io returned `403 RBAC: access denied`. IPv6 was unavailable on the VM. GHCR and Quay returned expected unauthenticated registry responses. A GHCR third-party mirror successfully provided an amd64 Debian trixie image.

Historical mirror digest: `sha256:fac46bff2e02f51425b6e33b0e1169f55dfb053d83511ca28aa50c09fd5ed7a4`. This is a recorded mirror digest, not a security endorsement or independent proof that it is the official Docker Hub image. Prefer a trusted official base or a verified approved mirror. Do not bypass an organization's access policy.

Tagging the bare Debian image as `wdmycloud-build` caused `git: command not found` because the orchestrator skipped the actual Dockerfile build. The correction was to tag the base as `debian:trixie`, remove the incorrect build-image tag and build the actual toolchain image locally with `docker build --pull=false -t wdmycloud-build:latest .`. Toolchain verification passed.

## Incident 2: debootstrap stalled

The host and container could reach Debian package metadata, but full downloads were extremely slow (about 1.2 and 2.5 kB/s from the container and host in a 60-second test). HTTPS mirror range tests were much faster (about 1.10 MB/s Leaseweb and 0.88 MB/s NetCologne). Several package retries failed, and stale Docker container names caused conflicts.

The local change forwarded MIRROR into the container; previously assigning MIRROR to the host shell did not override the rootfs script. See [patches/0001-forward-mirror.patch](../patches/0001-forward-mirror.patch). The command used for the successful build selected Leaseweb's Debian main mirror. Security archive remained the separate Debian security endpoint. Do not skip repository signature checks or security updates.

```sh
export MIRROR=https://mirror.leaseweb.com/debian
./build.sh kernel
./build.sh bootscr
./build.sh tools
./build.sh installer
./build.sh recovery
./build.sh rootfs
./build.sh release
./build.sh check
```

The above is the staged workflow; final historical execution also rebuilt all stages. Stopping a stuck build must precede starting another container with the same name. The rootfs script deletes its incomplete work/rootfs on restart; confirm that path before rerunning.

## Results

- Kernel: Linux 6.18.66; uImage 5,832,070 bytes, under stock 10 MiB window.
- BusyBox 1.38.0 and mdadm 4.4: stripped statically-linked ARM executables.
- Both boot environment images: 1 MiB.
- Rootfs: Debian 13.8 armhf, 481 MiB staged filesystem, ext4 image exactly 2,047,803,392 bytes.
- Build-time warnings included missing /proc or /dev/pts in the chroot, and compilation warnings. Build reached ROOTFS_OK and image fsck was clean, but passing build checks is not proof of correct first-boot behavior.
- RELEASE_OK and CHECK_OK. ELF stripping checks reported zero unstripped files; eight payload checksums verified on Linux, Windows and the NAS.
- Release: `b6842e2-dirty`. See [artifact sizes](../evidence/build-artifacts.csv).

The source fix committed later was not incorporated into a newly built rootfs during this project phase. Keep the original binary release separate from the corrected running device.
