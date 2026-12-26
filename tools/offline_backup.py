#!/usr/bin/env python3
"""Linux offline reader for the documented 2 TB GPT layout. Default is dry-run.

Not a restore/repair utility. Requires an already read-only source disk.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess

SECTOR = 512
SECTORS = 3907029168
PARTS = {1:(1032192,3999744), 2:(5031936,3999744), 3:(30720,1001472),
         5:(9031680,194560), 6:(9226240,196608), 7:(9422848,2048),
         8:(9424896,4096)}
EXPECTED = {**PARTS, 4:(9428992,3897600000)}
CHUNK = 4 * 1024 * 1024

def text(cmd):
    return subprocess.check_output(cmd, text=True).strip()

def inspect(device):
    path = Path(device).resolve(strict=True)
    if not stat.S_ISBLK(path.stat().st_mode):
        raise ValueError("not a block device")
    name = path.name
    sysdev = Path("/sys/class/block")/name
    if (sysdev/"partition").exists():
        raise ValueError("select the whole physical disk")
    if text(["blockdev","--getro",str(path)]) != "1":
        raise ValueError("source is not read-only; arrange safe offline read-only access first")
    if int((sysdev/"size").read_text()) != SECTORS or int(text(["blockdev","--getss",str(path)])) != SECTOR:
        raise ValueError("disk geometry differs from documented specimen")
    report=json.loads(text(["lsblk","-J","-b","-o","NAME,PATH,TYPE,MODEL,RO,MOUNTPOINTS,PTTYPE",str(path)]))
    disk=report["blockdevices"][0]
    if disk["type"]!="disk" or disk["pttype"]!="gpt" or not disk.get("model","").strip().startswith("WDC WD20EFRX"):
        raise ValueError("model or GPT layout differs from documented specimen")
    children=disk.get("children",[])
    if len(children)!=8 or any(c["type"]!="part" or c.get("children") for c in children):
        raise ValueError("unexpected partition topology/active RAID or mapper")
    paths={}
    swap_paths={str(Path(line.split()[0]).resolve()) for line in Path("/proc/swaps").read_text().splitlines()[1:] if line.split()}
    for item in [disk,*children]:
        cpath=Path(item["path"]).resolve()
        s=Path("/sys/class/block")/cpath.name
        if any(item.get("mountpoints") or []) or str(cpath) in swap_paths or list((s/"holders").iterdir()):
            raise ValueError(f"{cpath} is mounted, active swap, or has holders")
        if text(["blockdev","--getro",str(cpath)])!="1":
            raise ValueError(f"{cpath} is not read-only")
        if item is disk:
            continue
        number=int((s/"partition").read_text())
        if number in paths:
            raise ValueError("duplicate partition number")
        start,size=int((s/"start").read_text()),int((s/"size").read_text())
        if EXPECTED.get(number)!=(start,size):
            raise ValueError("partition geometry mismatch")
        paths[number]=(cpath,size*SECTOR)
    if set(paths)!=set(EXPECTED):
        raise ValueError("missing expected partitions")
    tasks=[("gpt-primary.bin",path,0,34*SECTOR),
           ("gpt-backup.bin",path,(SECTORS-33)*SECTOR,33*SECTOR)]
    tasks.extend((f"partition-{n}.img",paths[n][0],0,paths[n][1]) for n in sorted(PARTS))
    return tasks

def digest_range(source, offset, size, output=None):
    """Read exactly size bytes; never open source writable."""
    h=hashlib.sha256()
    remaining=size
    with open(source,"rb",buffering=0) as f:
        f.seek(offset)
        while remaining:
            block=f.read(min(CHUNK,remaining))
            if not block:
                raise IOError("short source read")
            h.update(block)
            if output is not None:
                output.write(block)
            remaining-=len(block)
    return h.hexdigest()

def capture(tasks,destination):
    destination.mkdir(parents=False,exist_ok=False)
    lines=[]
    for name,src,offset,size in tasks:
        if text(["blockdev","--getro",str(src)])!="1":
            raise RuntimeError("source no longer read-only")
        partial=destination/(name+".partial")
        print(f"Reading {name} ({size:,} bytes)",flush=True)
        with partial.open("xb") as out:
            source_hash=digest_range(src,offset,size,out)
            out.flush()
            os.fsync(out.fileno())
        local_hash=digest_range(partial,0,size)
        verify_hash=digest_range(src,offset,size)
        if partial.stat().st_size!=size or not source_hash==local_hash==verify_hash:
            raise IOError(f"verification failed: {name}; partial retained")
        partial.rename(destination/name)
        lines.append(f"{local_hash}  {name}")
        print(f"Verified {name}",flush=True)
    (destination/"SHA256SUMS").write_text("\n".join(lines)+"\n",encoding="ascii")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device",required=True)
    parser.add_argument("--output",required=True,type=Path,help="new private directory on a separate disk")
    parser.add_argument("--capture",action="store_true")
    parser.add_argument("--confirm-offline",action="store_true")
    args=parser.parse_args()
    if os.name!="posix" or not Path("/sys/class/block").exists():
        parser.error("Linux rescue environment required")
    tasks=inspect(args.device)
    for name,_,offset,size in tasks:
        print(f"{name}: offset={offset} size={size}")
    if not args.capture:
        print("DRY RUN — no files written")
        return
    if not args.confirm_offline:
        parser.error("confirm source is offline and destination is on separate physical storage")
    destination=args.output.resolve()
    if destination.exists():
        parser.error("output must be a new directory")
    total=sum(x[3] for x in tasks)
    fs=os.statvfs(destination.parent)
    if fs.f_bavail*fs.f_frsize < total+1024*1024:
        parser.error("insufficient free space at destination")
    capture(tasks,destination)

if __name__=="__main__":
    main()
