#!/usr/bin/env python3
"""check_missing_files.py
Checks for filenames mentioned in dataset CSV but missing in videos folder.
Usage:
  python3 check_missing_files.py --index dataset_index.csv --videos-root "/Users/..."
"""
import argparse, csv
from pathlib import Path
DEFAULT_VIDEOS_ROOT = Path("/Users/mubashir/Library/CloudStorage/GoogleDrive-<yourID>/My Drive/VidGuard/videos/")
def check(index_csv: Path, videos_root: Path):
    videos_root = Path(videos_root)
    missing = []
    with open(index_csv, newline='') as f:
        reader = csv.DictReader(f)
        for r in reader:
            fp = r.get('filepath','').strip()
            fname = r.get('filename','').strip()
            if fp:
                if not Path(fp).exists():
                    missing.append((fname, fp))
            else:
                matches = list(videos_root.rglob(fname))
                if not matches:
                    missing.append((fname, 'NOT_FOUND_IN_FOLDER'))
    if not missing:
        print("All files present.")
    else:
        print(f"{len(missing)} missing files:")
        for fname, desc in missing[:200]:
            print(fname, desc)
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument('--index', default='dataset_index.csv')
    ap.add_argument('--videos-root', default=str(DEFAULT_VIDEOS_ROOT))
    args = ap.parse_args()
    check(Path(args.index), Path(args.videos_root))
