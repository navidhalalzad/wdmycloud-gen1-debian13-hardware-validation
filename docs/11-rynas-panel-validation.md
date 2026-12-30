# 11 — Rynas ARMv7 Management Panel Validation

**Validation date:** 2026-12-29  
**Reference device:** WD My Cloud Gen1  
**Platform:** Debian GNU/Linux 13 (trixie), armhf, Linux 6.18.66  
**Rynas version:** 0.9.111  
**Target ABI:** ARMv7 hard-float

## Scope

This report records the initial deployment of the Rynas management stack on the WD My Cloud Gen1 reference device. It complements the firmware and hardware-validation reports; it does not replace them.

## Build Evidence

The Rynas 0.9.111 application components were reported as successfully built for ARMv7 hard-float:

- `rynasd`
- `rynas-web`
- `rynas-photos`
- `rynas-surveillance`

Four dependency-tree reports were captured for `rynasd` and `rynas-web`, with normal and feature-enabled dependency views. They establish the dependency graph used for the analysis, not runtime support for every dependency or feature.

Compatibility work recorded during this effort includes targeted handling for `socket2` 0.5.10 and 0.6.5, a vendored `quanta` 0.12.6 compatibility copy, and Linux libc compatibility adjustments in the application code. The exact source commit and artifact hashes must be recorded after the pending development-worktree changes are reconciled with Git.

## On-Device Results

The following initial checks were reported successful on the NAS:

| Check | Result |
|---|---|
| Rynas daemon process | Started |
| Rynas web service | Started |
| HTTPS management endpoint | Reachable on port 8443 |
| Authentication | Successful |
| Dashboard | Loaded successfully |

The public report intentionally omits the private IP address, account names, passwords, certificates, host keys and other local network identifiers.

## What This Demonstrates

The result demonstrates that the ARMv7-built daemon and web service can be deployed and started on the reference Debian system, and that an authenticated browser session can reach the dashboard.

It is a significant milestone beyond a cross-compilation-only result.

## What This Does Not Yet Demonstrate

The following remain unverified or incomplete:

- Every dashboard page and API endpoint.
- Every read-only system inspection function.
- Any write or destructive storage operation.
- Background workers and optional application runtime behavior.
- Photos and Surveillance runtime operation on a 227 MiB system.
- Memory and CPU consumption under realistic load.
- Behavior during service restart, NAS reboot and unexpected process termination.
- Long-duration stability and memory leak behavior.
- Reproducible installation from a clean Git revision and artifact provenance.

Do not infer that a component is production-ready merely because it compiled or the dashboard loaded.

## Required Follow-Up Tests

1. Rebuild all deployed binaries from a clean worktree and record the exact Git commit.
2. Verify binary architecture, dynamic dependencies and hashes.
3. Record service unit files, service users, permissions and startup ordering.
4. Test login, logout, session expiry and representative authenticated API requests.
5. Exercise the supported read-only dashboard functions.
6. Confirm that unsupported or destructive actions remain unavailable or require explicit authorization.
7. Measure idle and peak memory, CPU, process count and thread count.
8. Test service restart and a controlled NAS reboot.
9. Review logs and OOM behavior under a controlled workload.
10. Publish sanitized logs and screenshots only after checking for private identifiers.

## Relationship to the Other Repositories

- [Rynas Legacy](https://github.com/navidhalalzad/rynas-legacy) owns the Rust application, ARM compatibility changes, UI, API and application-level tests.
- [WD My Cloud Gen1 Debian](https://github.com/navidhalalzad/wdmycloud-gen1-debian) owns the Debian firmware, kernel, boot flow, installer and recovery environment.
- This repository owns independent device observations, test evidence and hardware recovery procedures.

For a reproducible result, record the firmware commit, Rynas commit, installed artifact hashes and test date together.

**Status:** Initial Rynas panel deployment and authenticated dashboard access demonstrated; comprehensive feature, resource and stability validation pending.
