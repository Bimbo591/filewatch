# FileWatch: File Integrity Monitor

A Python tool that calculates SHA-256 hashes for files, so any change to a file can be detected.

## Legal and Ethical Note

Scanning or attacking systems you do not own or have written permission to test is illegal. This tool only monitors my own test folder.

## How It Works

A cryptographic hash turns a file's contents into a fixed-length fingerprint. The same content always gives the same hash. Changing even one character gives a completely different hash. This is the foundation of file integrity checking.

## Setup

1. Install Python 3.
2. Create a folder called `test_folder` next to `filewatch.py` and add a few small text files.

## Usage

    python filewatch.py

The script prints the SHA-256 hash of every file in `test_folder`. Files are read in 4096-byte chunks, so it also works for large files. Missing or unreadable files are reported without crashing the script.

## Demo

Changing one character in `a.txt` changes its hash completely, while the other files stay the same. See the screenshots in this repo.
## Week 2: Baseline and Change Detection

FileWatch can save a baseline of file hashes and later check whether files were added, modified or deleted.

### Usage

Create a baseline of the folder:
python filewatch.py baseline test_folder

Check the folder against the baseline:
python filewatch.py check test_folder

### Run the tests
python -m pytest

### How it works
- The baseline is saved in baseline.json as relative file paths and SHA-256 hashes.
- Subfolders are included.
- Added and deleted files are found by comparing the file paths.
- Modified files are found by comparing the hashes.
## Continuous Monitoring (Week 3)

The `watch` command re-checks the folder every N seconds, logs every change to `filewatch.log`, and shows a coloured alert in the terminal.

### Usage

```
python filewatch.py baseline test_folder
python filewatch.py watch test_folder --interval 3
```

Press Ctrl+C to stop the monitor cleanly.

### Configuration

Settings live in `filewatch_config.json`:

```json
{
  "interval": 5,
  "ignore": ["*.tmp", "*.swp", ".git", "__pycache__", "filewatch.log", "baseline.json"]
}
```

- `interval`: seconds between checks (can be overridden with `--interval`).
- `ignore`: file or folder patterns that never trigger alerts. A pattern matches a full path or any single file or folder name in it.

### Alerts

- Red: MODIFIED
- Green: ADDED
- Yellow: DELETED

### Logging

Every change is written to `filewatch.log` with a timestamp:

```
2026-11-29 14:02:11 | INFO | MODIFIED a.txt
```

### Error handling

Permission errors and files that disappear during a scan are logged as warnings and the monitor keeps running.

### Legal and ethical note

Only monitor folders you own or have written permission to monitor.