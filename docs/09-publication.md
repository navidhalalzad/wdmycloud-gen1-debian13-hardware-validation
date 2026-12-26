# 09 — Publishing on GitHub

## Recommended two-repository strategy

1. An independent public report (this directory): our deployment, diagnostics, sanitized evidence, tools, and contribution record.
2. A fork of frebergguru/wdmycloud-gen1-debian: retain history and original MIT notice, apply the SSH patch on a branch, submit a pull request. Never change upstream authorship.

Repository owner: `navidhalalzad`. Proposed repository name: `wdmycloud-gen1-debian13-hardware-validation`. Suggested public description: "Independent real-hardware deployment, Windows network recovery, and first-boot SSH repair for WD My Cloud Gen 1 Debian 13."

## Before publication

- Use the approved public GitHub identity, `navidhalalzad`, and an email already verified in your GitHub account (or the GitHub-provided private commit email).
- Choose your new-content license; preserve upstream license and notices in a fork.
- Review every file for IP/MAC/serial/host-key/credential values, private user paths and backup contents. The report uses example addresses and a dummy MAC; raw logs and real identifying data are absent.
- Do not copy the existing WDMyCloud-Project tree wholesale. Keep 01-Stock-Backup, Firmware binaries, ISO, private logs, venv and backups outside the public directory.
- Check every staged file with `git status --short` and `git diff --cached --stat`. The .gitignore is an additional precaution, not a privacy guarantee.

## Windows publishing instructions (new empty report repository)

Open PowerShell inside the extracted independent report repository. Create an empty private GitHub repository for initial review, without auto-generated README or license; make it public after reviewing its contents. GitHub CLI is optional; the normal Git HTTPS push also works with Git Credential Manager.

```powershell
git init -b main
git config user.name "navidhalalzad"
git add .
git status --short
git diff --cached --stat
git commit -m "Document WD My Cloud Gen1 Debian 13 real-hardware validation"
git remote add origin https://github.com/navidhalalzad/wdmycloud-gen1-debian13-hardware-validation.git
git push -u origin main
```

Confirm that the repository belongs to the intended GitHub account and that the name is available before pushing. Authenticate through the trusted GitHub login flow; never paste tokens into source files or commit messages. If GitHub CLI is installed and logged in, `gh repo create <name> --private --source=. --remote=origin --push` can replace the remote-add/push step, provided the destination name is correct and no origin is configured.

## Upstream contribution

Fork the upstream repository from GitHub. Use a clean checkout based on b6842e2 or adapt the patch to current main. Apply only the reviewed SSH modification; do not include unrelated working-tree changes.

```sh
git switch -c fix/ssh-first-boot-hostkeys
git apply /path/to/0002-ssh-hostkeys-order.patch
git diff --check
git diff
git add rootfs/overlay/etc/systemd/system/ssh.service.d/hostkeys.conf
git commit -m "Fix SSH host key generation order on first boot"
```

Push the branch to your fork, then open a PR to upstream. See [proposed PR body](../patches/UPSTREAM-PR.md). Review current upstream first: the issue might already have been fixed.

## Priority statement

The original README distinguished its working manual installation from a previously untested automatic installer. Our evidence demonstrates the automatic pipeline and identifies a first-boot bug in the studied revision. Say "independent real-hardware validation of the one-shot installer" and cite the original project. Do not use "world first" or claim first in a country without corroborating evidence.
