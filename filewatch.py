"""FileWatch - a simple file integrity monitor.

Only use this tool on folders you own or have written permission to monitor.
"""
import os
import argparse
import hashlib
import json
import sys
import logging
import time
import fnmatch
from pathlib import Path
def setup_logging(log_file="filewatch.log"):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
BASELINE_FILE = "baseline.json"
CONFIG_FILE = "filewatch_config.json"
DEFAULT_CONFIG = {"interval": 5, "ignore": []}


def load_config(config_path=CONFIG_FILE):
    """Load settings from the config file, or use defaults if it's missing."""
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return {**DEFAULT_CONFIG, **json.load(f)}
    except FileNotFoundError:
        return dict(DEFAULT_CONFIG)


def is_ignored(rel_path, patterns):
    """True if the path (or any folder/file name in it) matches an ignore pattern."""
    parts = rel_path.split("/")
    for pattern in patterns:
        if fnmatch.fnmatch(rel_path, pattern):
            return True
        if any(fnmatch.fnmatch(part, pattern) for part in parts):
            return True
    return False

def hash_file(path, chunk_size=4096):
    """Return the SHA-256 hash of a file, or None if it can't be read."""
    sha = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            while chunk := f.read(chunk_size):
                sha.update(chunk)
    except (FileNotFoundError, PermissionError, OSError) as e:
        logging.warning("COULD NOT READ %s: %s", path, e)
        return None
    return sha.hexdigest()

def build_snapshot(folder, ignore=None):
    """Walk folder (including subfolders) -> {relative_path: hash}."""
    ignore = ignore or []
    folder = Path(folder)
    snapshot = {}
    for path in sorted(folder.rglob("*")):
        rel = path.relative_to(folder).as_posix()
        if is_ignored(rel, ignore):
            continue
        try:
            if path.is_file():
                digest = hash_file(path)
                if digest is not None:
                    snapshot[rel] = digest
        except OSError as e:
            logging.warning("SKIPPED %s: %s", rel, e)
    return snapshot

def save_baseline(snapshot, baseline_path=BASELINE_FILE):
    with open(baseline_path, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, indent=2, sort_keys=True)


def load_baseline(baseline_path=BASELINE_FILE):
    with open(baseline_path, "r", encoding="utf-8") as f:
        return json.load(f)


def compare(old, new):
    """Compare two snapshots -> (added, modified, deleted) sorted lists."""
    old_keys, new_keys = set(old), set(new)
    added = sorted(new_keys - old_keys)
    deleted = sorted(old_keys - new_keys)
    modified = sorted(p for p in old_keys & new_keys if old[p] != new[p])
    return added, modified, deleted


def print_report(added, modified, deleted):
    if not (added or modified or deleted):
        print("No changes detected.")
        return
    for title, files in (("ADDED", added), ("MODIFIED", modified), ("DELETED", deleted)):
        print(f"\n{title} ({len(files)})")
        for f in files:
            print(f"  - {f}")
        if not files:
            print("  (none)")

RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RESET = "\033[0m"


def alert_changes(added, modified, deleted):
    """Log every change to filewatch.log and show a coloured alert."""
    for label, files, colour in (
        ("ADDED", added, GREEN),
        ("MODIFIED", modified, RED),
        ("DELETED", deleted, YELLOW),
    ):
        for f in files:
            logging.info("%s %s", label, f)
            print(f"{colour}[ALERT] {label}: {f}{RESET}")
def cmd_baseline(folder, baseline_path, ignore=None):
    snapshot = build_snapshot(folder, ignore)
    save_baseline(snapshot, baseline_path)
    print(f"Baseline saved: {len(snapshot)} files -> {baseline_path}")


def cmd_check(folder, baseline_path, ignore=None):
    try:
        old = load_baseline(baseline_path)
    except FileNotFoundError:
        print(f"No baseline found at {baseline_path}. Run 'baseline' first.")
        return 2
    new = build_snapshot(folder, ignore)
    added, modified, deleted = compare(old, new)
    print_report(added, modified, deleted)
    return 1 if (added or modified or deleted) else 0


def cmd_watch(folder, baseline_path, interval, ignore=None):
    os.system("")  # lets coloured text work in the Windows terminal
    try:
        old = load_baseline(baseline_path)
    except FileNotFoundError:
        print(f"No baseline found at {baseline_path}. Run 'baseline' first.")
        return 2

    print(f"Watching '{folder}' every {interval}s. Press Ctrl+C to stop.")
    logging.info("WATCH STARTED folder=%s interval=%s", folder, interval)
    try:
        while True:
            new = build_snapshot(folder, ignore)
            added, modified, deleted = compare(old, new)
            if added or modified or deleted:
                alert_changes(added, modified, deleted)
                old = new  # so the same change isn't reported again next round
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nMonitor stopped.")
        logging.info("WATCH STOPPED")
    return 0

def main(argv=None):
    parser = argparse.ArgumentParser(description="FileWatch - file integrity monitor")
    parser.add_argument("command", choices=["baseline", "check", "hash", "watch"])
    parser.add_argument("folder", nargs="?", default="test_folder")
    parser.add_argument("--baseline", default=BASELINE_FILE)
    parser.add_argument("--config", default=CONFIG_FILE)
    parser.add_argument("--interval", type=int, default=None,
                        help="seconds between checks (watch only)")
    args = parser.parse_args(argv)

    setup_logging()
    config = load_config(args.config)
    ignore = config["ignore"]
    interval = args.interval or config["interval"]

    if args.command == "baseline":
        cmd_baseline(args.folder, args.baseline, ignore)
    elif args.command == "check":
        return cmd_check(args.folder, args.baseline, ignore)
    elif args.command == "watch":
        return cmd_watch(args.folder, args.baseline, interval, ignore)
    elif args.command == "hash":
        for name, digest in build_snapshot(args.folder, ignore).items():
            print(f"{digest}  {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())