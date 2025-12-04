#!/usr/bin/env python3
"""copy_real_and_fake.py
Reads dataset_index.csv and copies files into dataset_clean/REAL and dataset_clean/FAKE
Usage:
  python3 copy_real_and_fake.py --index dataset_index.csv --out dataset_clean --videos-root "/Users/..."
"""
import argparse, csv, shutil
from pathlib import Path
DEFAULT_VIDEOS_ROOT = Path("/Users/mubashir/Library/CloudStorage/GoogleDrive-<yourID>/My Drive/VidGuard/videos/")
def copy_files(index_csv: Path, out_root: Path, videos_root: Path):
    out_root = Path(out_root)
    real_dir = out_root / 'REAL'
    fake_dir = out_root / 'FAKE'
    unknown_dir = out_root / 'UNKNOWN'
    real_dir.mkdir(parents=True, exist_ok=True)
    fake_dir.mkdir(parents=True, exist_ok=True)
    unknown_dir.mkdir(parents=True, exist_ok=True)
    stats = {'REAL':0, 'FAKE':0, 'UNKNOWN':0}
    with open(index_csv, newline='') as f:
        reader = csv.DictReader(f)
        for r in reader:
            fp = r.get('filepath','').strip()
            fname = r.get('filename','').strip()
            label = (r.get('label') or '').strip().upper()
            if fp and Path(fp).exists():
                src = Path(fp)
            else:
                matches = list(Path(videos_root).rglob(fname))
                if matches:
                    src = matches[0]
                else:
                    print("File not found for", fname)
                    continue
            if label == 'REAL':
                dst = real_dir / src.name
                shutil.copy2(src, dst)
                stats['REAL'] += 1
            elif label == 'FAKE':
                dst = fake_dir / src.name
                shutil.copy2(src, dst)
                stats['FAKE'] += 1
            else:
                dst = unknown_dir / src.name
                shutil.copy2(src, dst)
                stats['UNKNOWN'] += 1
    print("Copied counts:", stats)
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument('--index', default='dataset_index.csv')
    ap.add_argument('--out', default='dataset_clean')
    ap.add_argument('--videos-root', default=str(DEFAULT_VIDEOS_ROOT))
    args = ap.parse_args()
    copy_files(Path(args.index), Path(args.out), Path(args.videos_root))
