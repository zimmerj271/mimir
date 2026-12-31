#!/usr/bin/env python3
"""Print a composed architecture candidate slice and exact pinned canonical source records.

Optional review utility; not part of the Mimir backend or ASEF runtime. No network.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent

def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def main() -> None:
    manifest = json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))
    modules = manifest["modules"]
    records = manifest["requirements"]
    decisions = manifest["decisions"]
    sections = manifest["canonical_sections"]
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, help="Mimir local checkout at pinned architecture documents")
    p.add_argument("--module", choices=sorted(modules), help="One proposed architecture module")
    p.add_argument("--ids", nargs="+", default=[], metavar="SYS-ID", help="Exact approved requirement IDs")
    p.add_argument("--decision", action="append", default=[], help="Exact D00/D01 ID; repeatable")
    p.add_argument("--section", action="append", default=[], help="Complete canonical SAD section number; repeatable")
    p.add_argument("--policies", action="append", default=[], help="Canonical section with individually indexed requirement blocks excluded; repeatable")
    p.add_argument("--all-primary", action="store_true", help="Print active requirements primarily allocated to selected module")
    p.add_argument("--include-deferred", action="store_true", help="Explicitly include deferred primary IDs (not implementation obligations)")
    p.add_argument("--list-modules", action="store_true", help="Show module names and primary record counts")
    args = p.parse_args()
    if args.list_modules:
        for name, m in modules.items():
            print(f"{name:15} {m['path']:28} {len(m['primary_requirements'])} primary records")
        return
    if not (args.module or args.ids or args.decision or args.section or args.policies):
        p.error("select --module, --ids, --decision, --section, --policies or --list-modules")
    if args.all_primary and not args.module:
        p.error("--all-primary requires --module")
    ids = list(args.ids)
    if args.all_primary:
        ids += [x for x in modules[args.module]["primary_requirements"]
                if args.include_deferred or records[x]["status"] != "deferred"]
    if set(ids) - set(records):
        p.error("unknown requirement ID(s): " + ", ".join(sorted(set(ids) - set(records))))
    if set(args.decision) - set(decisions):
        p.error("unknown decision ID(s): " + ", ".join(sorted(set(args.decision) - set(decisions))))
    requested_sections = set(args.section) | set(args.policies)
    if requested_sections - set(sections):
        p.error("unknown section(s): " + ", ".join(sorted(requested_sections - set(sections))))
    selected = [(i, records[i]) for i in dict.fromkeys(ids)]
    selected += [(i, decisions[i]) for i in dict.fromkeys(args.decision)]
    # For a policy-only read, preserve all other canonical subsection text.
    for i in dict.fromkeys(args.policies):
        sec = sections[i]
        spans = sorted((max(r["start"], sec["start"]), min(r["end"], sec["end"]))
                       for r in records.values()
                       if r["source"] == sec["source"] and r["start"] <= sec["end"] and r["end"] >= sec["start"])
        cursor = sec["start"]
        for start, end in spans:
            if cursor < start:
                selected.append((f"Section {i} non-requirement text", {**sec, "start": cursor, "end": start - 1}))
            cursor = max(cursor, end + 1)
        if cursor <= sec["end"]:
            selected.append((f"Section {i} non-requirement text", {**sec, "start": cursor}))
    selected += [(f"Section {i}", sections[i]) for i in dict.fromkeys(args.section)]
    # A complete section already includes its requirements/decisions; do not print them twice.
    selected = [(label, r) for label, r in selected
                if not any(r["source"] == other["source"] and
                           other["start"] <= r["start"] and other["end"] >= r["end"] and
                           (other["start"], other["end"]) != (r["start"], r["end"])
                           for _, other in selected)]
    amendment = manifest.get("governance_amendment")
    lines = {}
    # Check each requested source before emitting any output.
    if selected and not args.repo:
        p.error("--repo is required to print canonical source slices")
    for key in {r["source"] for _, r in selected}:
        src = manifest["sources"][key]
        path = args.repo / src["path"]
        try:
            b = path.read_bytes()
        except OSError as e:
            p.error(f"cannot read {path}: {e}")
        actual = git_blob(b)
        if actual != src["blob"]:
            p.error(f"source revision mismatch: {path}; expected blob {src['blob']}, found {actual}. Refresh and reconcile source locators before use.")
        lines[key] = b.decode("utf-8").splitlines()
    if amendment and (args.module or any(
        label in amendment["historical_provisions_affected"] or label.startswith("Section 0")
        for label, _ in selected
    )):
        print("GOVERNANCE NOTICE: The owner approved incremental outcome-driven design "
              "on 2026-12-31. D00-14 records this amendment; read "
              + amendment["path"] + " for the scoped change. No upfront comprehensive "
              "SDD gate remains in the approved direction. Coherent architecture baseline approval is pending.\n")
    module_names = list(dict.fromkeys(
        ([args.module] if args.module else []) +
        [sections[i]["module"] for i in sorted(requested_sections) if "module" in sections[i]]
    ))
    for name in module_names:
        module = modules[name]
        print(f"# Architecture module (candidate): {name}\n")
        print((BASE / module["path"]).read_text(encoding="utf-8"))
        if not selected:
            print("NOTE: module is a candidate view, not the complete governing text. Select applicable canonical source IDs and sections before binding decisions.")
    for label, r in selected:
        src = manifest["sources"][r["source"]]
        print(f"\n---\nSource: {src['path']}:{r['start']}–{r['end']} | {label} | {r['status']}\n")
        if r["status"] == "deferred":
            print("DEFERRED: not an active V1 implementation or acceptance requirement.\n")
        if r["status"] == "composition_index_pending_baseline":
            print("COMPOSED NAVIGATION: linked architecture module printed above; coherent baseline review pending.\n")
        if r["status"] == "approved_historical_amended":
            print("HISTORICAL APPROVAL: read with D00-14 and governance-amendment.md.\n")
        if label.startswith("Section ") and "non-requirement text" in label:
            print("POLICY SLICE: individually indexed requirements omitted; select applicable requirement IDs separately.\n")
        print("\n".join(lines[r["source"]][r["start"]-1:r["end"]]))
if __name__ == "__main__":
    main()
