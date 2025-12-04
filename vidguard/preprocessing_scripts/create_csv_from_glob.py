#!/usr/bin/env python3
"""create_csv_from_glob.py
Scans a videos folder and creates dataset_index.csv containing absolute filepaths and labels.
If a metadata CSV (like Gobal_metadata.csv) exists, it will be used to map labels by filename.
Defaults videos_root to:
  /Users/mubashir/Library/CloudStorage/GoogleDrive-<yourID>/My Drive/VidGuard/videos/
Usage:
  python3 create_csv_from_glob.py --videos-root "/Users/..." --meta /path/to/Gobal_metadata.csv --out dataset_index.csv
"""
import argparse
import csv
from pathlib import Path
VIDEO_EXTS = {'.mp4', '.mov', '.avi', '.mkv', '.webm', '.flv', '.mpeg', '.mpg'}
DEFAULT_VIDEOS_ROOT = Path("/Users/mubashir/Library/CloudStorage/GoogleDrive-<yourID>/My Drive/VidGuard/videos/")
def load_meta(meta_csv: Path):
    mapping = {}
    if not meta_csv or not meta_csv.exists():
        return mapping
    with open(meta_csv, newline='') as f:
        reader = csv.reader(f)
        rows = list(reader)
        # detect header row by checking for common header names
        if rows and any(cell.lower() in ('filename','label','filepath') for cell in rows[0]):
            f.seek(0)
            dr = csv.DictReader(open(meta_csv))
            for r in dr:
                fname = r.get('filename') or r.get('file') or None
                label = (r.get('label') or '').strip().upper()
                if fname:
                    mapping[fname.strip()] = label
        else:
            # no header, treat as filename,label per row
            for r in rows:
                if len(r) >= 2:
                    fname, label = r[0].strip(), r[1].strip().upper()
                    mapping[fname] = label
    return mapping
def scan_and_write(videos_root: Path, meta_csv: Path, out_csv: Path):
    videos_root = Path(videos_root)
    meta_map = load_meta(Path(meta_csv)) if meta_csv else {}
    rows = []
    for p in videos_root.rglob('*'):
        if p.is_file() and p.suffix.lower() in VIDEO_EXTS:
            fname = p.name
            label = meta_map.get(fname, '')
            rows.append({'filepath': str(p.resolve()), 'filename': fname, 'label': label})
    # Also include metadata entries that may be missing as rows (to detect missing)
    if meta_map:
        seen = set(r['filename'] for r in rows)
        for fname, label in meta_map.items():
            if fname not in seen:
                rows.append({'filepath': '', 'filename': fname, 'label': label})
    # write CSV
    with open(out_csv, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['filepath','filename','label'])
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    print(f"Wrote {len(rows)} rows to {out_csv}")
if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument('--videos-root', default=str(DEFAULT_VIDEOS_ROOT))
    p.add_argument('--meta', default='Gobal_metadata.csv', help='metadata CSV mapping filename -> label (optional)')
    p.add_argument('--out', default='dataset_index.csv')
    args = p.parse_args()
    scan_and_write(Path(args.videos_root), Path(args.meta), Path(args.out))
