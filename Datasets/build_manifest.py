# -*- coding: utf-8 -*-
"""Write DATASET_MANIFEST.md: file sizes, SHA-256, source, revision, licence, and (for Hugging Face
files) whether our local SHA-256 matches the official LFS hash. Run from the Datasets folder:
    python -I build_manifest.py
"""
import hashlib, json, os, urllib.request, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
TODAY = datetime.date.today().isoformat()

# name: (source URL, revision, licence, download note, [(local path, hf repo, hf path)])
DATASETS = {
    "HaluMem": ("https://huggingface.co/datasets/IAAR-Shanghai/HaluMem", "cb04336aa1b732d4b24f5186c552456b4099806e",
                "CC BY-NC-ND 4.0 (non-commercial, no derivatives: do not redistribute processed copies)",
                "Downloaded 2026-11-10 (Medium split only)",
                [("HaluMem/HaluMem-Medium.jsonl", "IAAR-Shanghai/HaluMem", "HaluMem-Medium.jsonl")]),
    "MemConflict": ("https://github.com/TaoZhen1110/MemConflict", "ec51d5d36e87f7665d1337f3a88cbde95fc2a964",
                    "No licence file in repository: research use only, do not redistribute without permission",
                    "Downloaded 2026-11-10 (full repository; benchmark file Data/Step4_4.jsonl)",
                    [("MemConflict/Data/Step4_4.jsonl", None, None)]),
    "Memora": ("https://github.com/geniesinc/Memora", "a6493188efc836d6511ed5e4163fe3ba87da30ff", "Apache-2.0",
               "Downloaded 2026-11-10 (full repository; data/ folder)", []),
    "MemoryAgentBench": ("https://huggingface.co/datasets/ai-hyz/MemoryAgentBench", "7ea066982b140a19337e17e60d45d4076e042faf",
                         "MIT", "Downloaded 2026-11-10 (Conflict_Resolution split only)",
                         [("MemoryAgentBench/Conflict_Resolution-00000-of-00001.parquet", "ai-hyz/MemoryAgentBench",
                           "data/Conflict_Resolution-00000-of-00001.parquet")]),
    "PersonaMem": ("https://huggingface.co/datasets/bowen-upenn/PersonaMem", "a8076d5608c93ba2a28983cd78aa99b01a163ae7",
                   "MIT", "Downloaded 2026-11-10 (32k and 128k settings)",
                   [(f"PersonaMem/{f}", "bowen-upenn/PersonaMem", f) for f in
                    ("questions_32k.csv", "shared_contexts_32k.jsonl", "questions_128k.csv", "shared_contexts_128k.jsonl")]),
    "LongMemEval": ("https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned", "98d7416c24c778c2fee6e6f3006e7a073259d48f (hashes match this main revision)",
                    "MIT", "Pre-existing in project folder; identity confirmed by hash match on 2026-11-10",
                    [(f"LongMemEval/{f}", "xiaowu0162/longmemeval-cleaned", f) for f in
                     ("longmemeval_s_cleaned.json", "longmemeval_oracle.json", "longmemeval_m_cleaned.json")]),
    "LoCoMo": ("https://github.com/snap-research/locomo", "3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376 (blob matches this main commit)",
               "Repository licence not detected by GitHub: check the repository before redistribution",
               "Pre-existing in project folder", [("locomo/locomo10.json", None, None)]),
}

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()

def git_blob_sha1(path):
    h = hashlib.sha1(f"blob {os.path.getsize(path)}\0".encode())
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()

def hf_lfs(repo, path):
    """Return ('sha256', oid) for LFS files or ('git', blob sha1) for plain git files."""
    try:
        url = f"https://huggingface.co/api/datasets/{repo}/tree/main/{os.path.dirname(path)}".rstrip("/")
        for item in json.load(urllib.request.urlopen(url, timeout=60)):
            if item.get("path") == path:
                lfs = item.get("lfs")
                return ("sha256", lfs["oid"]) if lfs else ("git", item.get("oid"))
    except Exception as e:
        return ("error", str(e))
    return ("error", "path not found")

GITHUB = {"MemConflict/Data/Step4_4.jsonl": ("TaoZhen1110/MemConflict", "Data/Step4_4.jsonl"),
          "locomo/locomo10.json": ("snap-research/locomo", "data/locomo10.json")}

def github_blob(repo, path):
    try:
        url = f"https://api.github.com/repos/{repo}/contents/{path}"
        return json.load(urllib.request.urlopen(url, timeout=60)).get("sha")
    except Exception as e:
        return f"error: {e}"

lines = [f"# Dataset manifest", "", f"Generated {TODAY} by `build_manifest.py`. SHA-256 is computed on the local file; "
         "`Official hash` is the LFS SHA-256 published by Hugging Face for the same path on its current main branch.", ""]
for name, (src, rev, lic, note, files) in DATASETS.items():
    lines += [f"## {name}", "", f"- Source: {src}", f"- Revision / commit: `{rev}`", f"- Licence: {lic}", f"- {note}", ""]
    if files:
        lines += ["| File | Size (bytes) | SHA-256 (local) | Official hash |", "| --- | --- | --- | --- |"]
        for local, repo, hpath in files:
            p = os.path.join(HERE, local)
            if not os.path.exists(p):
                lines.append(f"| {local} | missing | | |"); continue
            digest = sha256(p)
            check = "not checked"
            if repo:
                kind, oid = hf_lfs(repo, hpath)
                mine = digest if kind == "sha256" else git_blob_sha1(p)
                check = f"MATCH ({kind})" if oid == mine else f"DIFFERS ({kind}: {oid})"
            elif local in GITHUB:
                oid = github_blob(*GITHUB[local])
                check = "MATCH (GitHub blob)" if oid == git_blob_sha1(p) else f"DIFFERS (GitHub blob {oid})"
            lines.append(f"| {local} | {os.path.getsize(p):,} | `{digest}` | {check} |")
        lines.append("")
    if name == "Memora":
        n = sum(len(fs) for _, _, fs in os.walk(os.path.join(HERE, "Memora", "data")))
        lines += [f"- Files under `Memora/data`: {n}", ""]

out = os.path.join(HERE, "DATASET_MANIFEST.md")
open(out, "w", encoding="utf-8").write("\n".join(lines))
print(open(out, encoding="utf-8").read())
