import json
import datetime
from pathlib import Path
from typing import Dict, Any

def write_report(out_dir: Path, produced: Dict[str, Any], diff: Dict[str, Any]) -> None:
    """
    Write a human-friendly Markdown summary and a raw diff JSON.
    - out_dir / summary.md : Markdown report
    - out_dir / diff.json  : Machine-readable diff (handy for CI)
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    ts = datetime.datetime.utcnow().isoformat(timespec="seconds") + "Z"

    md_lines = []
    md_lines.append("# Consistency Report")
    md_lines.append("")
    md_lines.append(f"Generated: {ts}")
    md_lines.append("")

    # Canonical outputs per language
    for lang, obj in produced.items():
        md_lines.append(f"## Canonical Output: {lang}")
        md_lines.append("")
        md_lines.append("```json")
        md_lines.append(json.dumps(obj, indent=2, ensure_ascii=False))
        md_lines.append("```")
        md_lines.append("")

    # Diff summary
    mismatch_count = int(diff.get("mismatch_count", 0))
    md_lines.append("## Diff Summary")
    md_lines.append("")
    md_lines.append(f"Mismatch count: **{mismatch_count}**")
    md_lines.append("")

    if mismatch_count:
        md_lines.append("```json")
        md_lines.append(json.dumps(diff.get("diffs", []), indent=2, ensure_ascii=False))
        md_lines.append("```")
        md_lines.append("")

    # Write files
    (out_dir / "summary.md").write_text("\n".join(md_lines), encoding="utf-8")
    (out_dir / "diff.json").write_text(json.dumps(diff, indent=2, ensure_ascii=False), encoding="utf-8")