#!/usr/bin/env python3
"""Upload an export from scripts/export-hf-dataset.py to the Hugging Face dataset, then prove it landed.

Usage:
    HF_TOKEN=... python3 scripts/sync-hf-dataset.py EXPORT_DIR [--dataset abe238/secrets-index] [--message MSG]

One commit: adds or replaces every exported file and deletes files under data/ that the export no longer writes.
Then downloads README.md, MANIFEST.json and every data file listed in the manifest at the new commit and checks
them byte for byte (data files by sha256). Exits non-zero on any difference.
"""
import argparse
import hashlib
import json
import os
import sys

from huggingface_hub import HfApi, hf_hub_download


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("export_dir")
    ap.add_argument("--dataset", default="abe238/secrets-index")
    ap.add_argument("--message", default="Export from abe238/secrets-index")
    a = ap.parse_args()
    token = os.environ.get("HF_TOKEN") or None
    if not token:
        sys.exit("FAIL HF_TOKEN is not set: the workflow passes the repository secret HF_TOKEN_SECRETS_INDEX in as HF_TOKEN")
    api = HfApi(token=token)
    info = api.upload_folder(repo_id=a.dataset, repo_type="dataset", folder_path=a.export_dir,
                             delete_patterns=["data/**"], commit_message=a.message)
    rev = getattr(info, "oid", None) or "main"
    print("committed: %s" % getattr(info, "commit_url", info))

    bad = []
    with open(os.path.join(a.export_dir, "MANIFEST.json"), "rb") as f:
        manifest = json.load(f)
    for name in ("README.md", "MANIFEST.json"):
        p = hf_hub_download(a.dataset, name, repo_type="dataset", revision=rev, token=token)
        if open(p, "rb").read() != open(os.path.join(a.export_dir, name), "rb").read():
            bad.append(name)
    for name, sha in manifest["sha256"].items():
        p = hf_hub_download(a.dataset, name, repo_type="dataset", revision=rev, token=token)
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        if h.hexdigest() != sha:
            bad.append(name)
    remote = {f for f in api.list_repo_files(a.dataset, repo_type="dataset", revision=rev, token=token)
              if f.startswith("data/")}
    extra = sorted(remote - set(manifest["sha256"]))
    bad += ["stale on the Hub: " + f for f in extra]
    if bad:
        sys.exit("FAIL the dataset differs from the export: %s" % ", ".join(bad))
    print("OK the dataset matches the export: README.md, MANIFEST.json and %d data files" % len(manifest["sha256"]))


if __name__ == "__main__":
    main()
