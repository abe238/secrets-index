#!/usr/bin/env python3
"""Make the Hugging Face Space hold exactly the files of a built site, then prove it.

Usage:
    python3 scripts/sync-hf-space.py BUILT_DIR [--space abe238/secrets-index] [--dry-run]

BUILT_DIR is the output of `scripts/build-site.sh BUILT_DIR --hf`.

Without --dry-run (needs HF_TOKEN with write access to the Space; in CI it comes from the secret HF_TOKEN_SECRETS_INDEX):
  1. compares every file in BUILT_DIR with the Space's current files, byte for byte
  2. if anything differs, makes one commit that adds, replaces and deletes files so the Space matches
  3. downloads every file of the Space again at the new commit and compares once more
With --dry-run: step 1 only, no token needed (the Space is public), nothing is written.

Exits non-zero, after listing every difference, if the Space does not match at the end.
.gitattributes is ignored on the Space side: Hugging Face keeps its own there.
"""
import argparse
import os
import sys
import tempfile

from huggingface_hub import CommitOperationAdd, CommitOperationDelete, HfApi

IGNORED_ON_SPACE = {".gitattributes"}


def local_files(root):
    out = {}
    for d, _, names in os.walk(root):
        for n in names:
            p = os.path.join(d, n)
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            with open(p, "rb") as f:
                out[rel] = f.read()
    return out


def space_files(api, space, revision):
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        for rel in api.list_repo_files(space, repo_type="space", revision=revision):
            if rel in IGNORED_ON_SPACE:
                continue
            p = api.hf_hub_download(space, rel, repo_type="space", revision=revision,
                                    local_dir=tmp, force_download=True)
            with open(p, "rb") as f:
                out[rel] = f.read()
    return out


def differences(want, have):
    missing = sorted(set(want) - set(have))
    extra = sorted(set(have) - set(want))
    changed = sorted(k for k in set(want) & set(have) if want[k] != have[k])
    return missing, extra, changed


def report(tag, want, have):
    missing, extra, changed = differences(want, have)
    for k in missing:
        print("DIFF %s: missing on the Space: %s" % (tag, k))
    for k in extra:
        print("DIFF %s: on the Space but not in the site: %s" % (tag, k))
    for k in changed:
        print("DIFF %s: content differs: %s (site %d bytes, Space %d bytes)" % (tag, k, len(want[k]), len(have[k])))
    n = len(missing) + len(extra) + len(changed)
    print("%s: %d site files, %d Space files, %d differences" % (tag, len(want), len(have), n))
    return missing, extra, changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("built_dir")
    ap.add_argument("--space", default="abe238/secrets-index")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--message", default="Sync from secrets-index")
    a = ap.parse_args()

    want = local_files(a.built_dir)
    if "index.html" not in want or "README.md" not in want:
        sys.exit("FAIL %s does not look like a --hf build (no index.html or README.md)" % a.built_dir)

    token = os.environ.get("HF_TOKEN") or None
    if not a.dry_run and not token:
        sys.exit("FAIL HF_TOKEN is not set: add a Hugging Face write token for the Space as the repository secret "
                 "HF_TOKEN_SECRETS_INDEX (the workflow passes it in as HF_TOKEN)")
    api = HfApi(token=token)

    rev = api.space_info(a.space).sha
    print("Space %s at %s" % (a.space, rev))
    missing, extra, changed = report("before", want, space_files(api, a.space, rev))
    if a.dry_run:
        sys.exit(1 if (missing or extra or changed) else 0)

    if missing or extra or changed:
        ops = [CommitOperationAdd(path_in_repo=k, path_or_fileobj=want[k]) for k in missing + changed]
        ops += [CommitOperationDelete(path_in_repo=k) for k in extra]
        info = api.create_commit(a.space, ops, repo_type="space", commit_message=a.message, parent_commit=rev)
        rev = info.oid
        print("committed %d changes to the Space: %s" % (len(ops), info.commit_url))
    else:
        print("Space already matches; nothing to commit")

    missing, extra, changed = report("after", want, space_files(api, a.space, rev))
    if missing or extra or changed:
        sys.exit("FAIL the Space does not match the site after the sync (see DIFF lines above)")
    print("OK the Space matches the site file for file")


if __name__ == "__main__":
    main()
