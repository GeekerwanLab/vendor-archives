#!/usr/bin/env python3
"""Download, verify SHA-256, and upload vendor-archives release assets via gh CLI."""
import argparse
import hashlib
import json
import subprocess
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def asset_filename(item: dict) -> str:
    if item.get("filename"):
        return item["filename"]
    return urllib.parse.unquote(item["url"].rsplit("/", 1)[-1])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tag", required=True, help="Release tag, e.g. archives-2026.12")
    ap.add_argument(
        "--cache",
        type=Path,
        help="Optional local cache directory to reuse already-downloaded files",
    )
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument(
        "--upload-existing",
        action="store_true",
        help="Upload missing/updated assets to an existing release with --clobber",
    )
    args = ap.parse_args()
    manifest = json.loads(
        (Path(__file__).resolve().parents[1] / "manifest.json").read_text()
    )
    missing_hashes = [a["id"] for a in manifest["archives"] if not a.get("sha256")]
    if missing_hashes:
        raise SystemExit(
            "Refusing to mirror entries without sha256 in manifest.json: "
            + ", ".join(missing_hashes)
        )

    with tempfile.TemporaryDirectory() as td:
        out = Path(td)
        sums = []
        files = []
        for item in manifest["archives"]:
            name = asset_filename(item)
            dst = out / name
            cached = (args.cache / name) if args.cache else None
            if cached and cached.is_file() and sha256(cached) == item["sha256"]:
                dst.write_bytes(cached.read_bytes())
            else:
                print(f"Fetching {name}...", flush=True)
                urllib.request.urlretrieve(item["url"], dst)
                actual = sha256(dst)
                if actual != item["sha256"]:
                    raise SystemExit(
                        f"SHA-256 mismatch for {name}: expected {item['sha256']}, got {actual}"
                    )
            sums.append(f"{item['sha256']}  {name}")
            files.append(str(dst))
        sumfile = out / "SHA256SUMS"
        sumfile.write_text("\n".join(sums) + "\n")
        files.append(str(sumfile))
        if args.dry_run:
            print(f"Verified {len(files) - 1} archives cleanly (dry-run).")
            return
        if args.upload_existing:
            subprocess.run(
                [
                    "gh",
                    "release",
                    "upload",
                    args.tag,
                    *files,
                    "--repo",
                    "GeekerwanLab/vendor-archives",
                    "--clobber",
                ],
                check=True,
            )
        else:
            subprocess.run(
                [
                    "gh",
                    "release",
                    "create",
                    args.tag,
                    *files,
                    "--repo",
                    "GeekerwanLab/vendor-archives",
                    "--title",
                    args.tag,
                ],
                check=True,
            )


if __name__ == "__main__":
    main()
