"""
Phase 2: Reproducible Dataset Acquisition Script
Downloads the MIT-licensed Indian pharmaceutical medicine catalog from Hugging Face:
  Source: https://huggingface.co/datasets/sinhal/indian-pharma-dataset-2026-augast
  File:   base_catalog.json (195,605 records, ~315 MB)
Preserves the raw downloaded file completely unchanged in data/raw/.
"""

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
import requests

DATASET_REPO = "sinhal/indian-pharma-dataset-2026-augast"
FILES_TO_FETCH = [
    {
        "filename": "base_catalog.json",
        "url": f"https://huggingface.co/datasets/{DATASET_REPO}/resolve/main/base_catalog.json",
        "required": True,
    },
    {
        "filename": "README.md",
        "url": f"https://huggingface.co/datasets/{DATASET_REPO}/raw/main/README.md",
        "required": False,
        "local_name": "source_README.md",
    },
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download_file(url: str, dest: Path, chunk_size: int = 1024 * 1024) -> int:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_dest = dest.with_suffix(dest.suffix + ".part")
    print(f"Downloading {url} -> {dest}")
    with requests.get(url, stream=True, timeout=60, headers={"User-Agent": "Tata1mg-SQL-Analytics/1.0"}) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        downloaded = 0
        with tmp_dest.open("wb") as f:
            for chunk in r.iter_content(chunk_size=chunk_size):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total:
                        pct = downloaded * 100.0 / total
                        if downloaded % (20 * chunk_size) < chunk_size or downloaded == total:
                            print(f"  Progress: {downloaded / (1024*1024):.1f} / {total / (1024*1024):.1f} MB ({pct:.1f}%)")
    os.replace(tmp_dest, dest)
    return downloaded


def main() -> int:
    project_root = Path(__file__).resolve().parent.parent
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "source_repository": f"https://huggingface.co/datasets/{DATASET_REPO}",
        "license": "MIT",
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "files": [],
    }

    for item in FILES_TO_FETCH:
        local_name = item.get("local_name", item["filename"])
        dest = raw_dir / local_name
        if dest.exists() and dest.stat().st_size > 0:
            print(f"Already exists (preserving raw file untouched): {dest} ({dest.stat().st_size:,} bytes)")
        else:
            try:
                download_file(item["url"], dest)
            except Exception as exc:
                print(f"Error downloading {item['url']}: {exc}", file=sys.stderr)
                if item["required"]:
                    return 1
                continue

        file_hash = sha256_file(dest)
        manifest["files"].append(
            {
                "filename": local_name,
                "url": item["url"],
                "size_bytes": dest.stat().st_size,
                "sha256": file_hash,
            }
        )

    manifest_path = raw_dir / "dataset_manifest.json"
    with manifest_path.open("w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"Saved dataset manifest: {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
