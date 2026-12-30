"""Optional cache of downloaded .deb files, never installed files or test output.

Restore only after apt-get update has authenticated fresh package indexes.
Every candidate is matched to an exact archive name, version, size and SHA256
from apt-cache, not from metadata supplied by the Actions cache.
"""
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ARCHIVES = Path("/var/cache/apt/archives")
MAX_FILE = 64 * 1024 * 1024
MAX_TOTAL = 300 * 1024 * 1024
MAX_FILES = 300
NAME = re.compile(r"([a-z0-9][a-z0-9+.-]*)_([a-zA-Z0-9.+~:%-]+)_([a-z0-9]+)\.deb")


def records(text):
    for block in text.split("\n\n"):
        record = {}
        for line in block.splitlines():
            if line and not line[0].isspace() and ": " in line:
                key, value = line.split(": ", 1)
                record[key] = value
        yield record


def matching_archive(filename, data, apt_records):
    match = NAME.fullmatch(filename)
    if not match:
        return False
    package, encoded_version, variant = match.groups()
    version = encoded_version.replace("%3a", ":").replace("%3A", ":")
    digest = hashlib.sha256(data).hexdigest()
    for record in apt_records:
        if record.get("Package") != package or record.get("Version") != version:
            continue
        # Ubuntu 26.04 can select optimized amd64v3 archives even when the
        # package's Architecture field says amd64. Match the filename variant
        # from signed Packages metadata rather than guessing from host arch.
        published = Path(record.get("Filename", "")).name
        if not published.startswith(package + "_") or not published.endswith("_" + variant + ".deb"):
            continue
        expected = f"{package}_{version.replace(':', '%3a')}_{variant}.deb"
        if filename != expected:
            continue
        if record.get("Size") == str(len(data)) and record.get("SHA256", "").lower() == digest:
            return True
    return False


def eligible(path):
    return (not path.is_symlink() and path.is_file() and NAME.fullmatch(path.name)
            and 0 < path.stat().st_size <= MAX_FILE)


def restore(cache):
    if not cache.is_dir() or cache.is_symlink():
        print("No apt archive cache; ordinary apt downloads remain enabled.")
        return
    count = skipped = total = scanned = files = 0
    with tempfile.TemporaryDirectory(prefix="verified-apt-archives-") as stage:
        for path in sorted(cache.iterdir()):
            if not eligible(path):
                continue
            size = path.stat().st_size
            if files >= MAX_FILES or scanned + size > MAX_TOTAL:
                break
            files += 1
            scanned += size
            package = NAME.fullmatch(path.name).group(1)
            lookup = subprocess.run(["apt-cache", "show", package], text=True,
                                    capture_output=True, check=False)
            if lookup.returncode:
                skipped += 1
                continue
            data = path.read_bytes()
            if not matching_archive(path.name, data, records(lookup.stdout)):
                skipped += 1
                continue
            # Copy verified bytes to a fresh local file; do not give sudo an
            # untrusted cache path or install a .deb directly via dpkg.
            verified = Path(stage) / path.name
            verified.write_bytes(data)
            destination = ARCHIVES / path.name
            if not destination.exists():
                subprocess.run(["sudo", "install", "-m", "0644", "--",
                                str(verified), str(destination)], check=True)
                count += 1
                total += len(data)
    print(f"Restored {count} signed-index-verified apt archives ({total} bytes); rejected {skipped}.")
    print("APT still resolves and installs its normal package plan.")


def collect(cache):
    if cache.is_symlink():
        raise ValueError("Refusing symlink cache directory")
    cache.mkdir(parents=True, exist_ok=True)
    count = total = 0
    for path in sorted(ARCHIVES.iterdir()):
        if not eligible(path):
            continue
        if total + path.stat().st_size > MAX_TOTAL:
            break
        dest = cache / path.name
        if dest.exists() or dest.is_symlink():
            continue
        shutil.copyfile(path, dest)
        count += 1
        total += path.stat().st_size
    print(f"Collected {count} downloaded apt archives ({total} bytes).")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in {"restore", "collect"}:
        raise SystemExit("usage: apt-archive-cache.py restore|collect CACHE_DIRECTORY")
    (restore if sys.argv[1] == "restore" else collect)(Path(sys.argv[2]))
