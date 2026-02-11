#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
import sys
from glob import glob
from pathlib import Path
from typing import Optional, Tuple

from canonicalize import canonicalize_json
from compare import compare_json
from report import write_report

# Repo root = one level above /harness
ROOT = Path(__file__).resolve().parents[1]


def _print(msg: str, verbose: bool) -> None:
    """Conditional stderr logging."""
    if verbose:
        print(msg, file=sys.stderr)


def run_cmd(cmd, cwd: Path, verbose: bool, env: Optional[dict] = None) -> Tuple[int, str, str]:
    """
    Run a command and return (rc, stdout, stderr) without raising immediately.
    This lets us detect MSVC linker errors and retry with GNU.
    """
    _print(f"[RUN] {' '.join(str(c) for c in cmd)}", verbose)
    proc = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, env=env)
    if verbose:
        if proc.stdout:
            _print(proc.stdout, verbose)
        if proc.stderr:
            _print(proc.stderr, verbose)
    return proc.returncode, proc.stdout, proc.stderr


def resolve_rust_bin_verbose(verbose: bool) -> Path:
    """
    Resolve vehcfg_runner_rust(.exe) considering:
      1) CARGO_TARGET_DIR (if set)
      2) Recursive glob under ROOT/target/**/release/
      3) Standard MSVC/GNU target folders under ROOT/target
    """
    exe = "vehcfg_runner_rust.exe" if os.name == "nt" else "vehcfg_runner_rust"
    checked = []

    # 1) CARGO_TARGET_DIR first (supports custom output folders)
    ctd = os.environ.get("CARGO_TARGET_DIR")
    if ctd:
        base = Path(ctd)
        cand = base / "release" / exe
        checked.append(cand)
        if cand.exists():
            _print(f"[RESOLVE] Found via CARGO_TARGET_DIR: {cand}", verbose)
            return cand
        matches = list(base.glob(f"**/release/{exe}"))
        if matches:
            _print(f"[RESOLVE] Found via CARGO_TARGET_DIR glob: {matches[0]}", verbose)
            return matches[0]

    # 2) Aggressive fallback: recursive glob under ROOT/target/**/release/
    base_target = ROOT / "target"
    g = str(base_target / "**" / "release" / exe)
    for path in glob(g, recursive=True):
        p = Path(path)
        checked.append(p)
        if p.exists():
            _print(f"[RESOLVE] Found via recursive glob: {p}", verbose)
            return p

    # 3) Standard locations (repo-local)
    candidates = [
        base_target / "release" / exe,                                  # MSVC default
        base_target / "x86_64-pc-windows-gnu" / "release" / exe,        # GNU
        base_target / "x86_64-pc-windows-msvc" / "release" / exe,       # explicit MSVC
    ]
    for c in candidates:
        checked.append(c)
        if c.exists():
            _print(f"[RESOLVE] Found at standard path: {c}", verbose)
            return c

    if verbose:
        _print("[RESOLVE] Searched these locations:", verbose)
        for p in checked:
            _print(f"  - {p}", verbose)
        _print("  (none existed)", verbose)

    # Return the MSVC default path to trigger a clear not-found error
    return base_target / "release" / exe


def build_rust_with_fallback(verbose: bool) -> None:
    """
    Try to build Rust runner with the default toolchain (MSVC on Windows).
    If we hit `link.exe` not found (or a typical MSVC linker error), retry with GNU target.
    We also FORCE CARGO_TARGET_DIR to ROOT/target, so output is predictable.
    """
    env = os.environ.copy()
    env["CARGO_TARGET_DIR"] = str(ROOT / "target")  # Force where cargo writes artifacts

    base = [
        "cargo", "build",
        "--manifest-path", str(ROOT / "runners/rust/Cargo.toml"),
        "--release"
    ]

    # 1) First attempt: "normal" build (MSVC by default on Windows)
    rc, out, err = run_cmd(base, ROOT, verbose, env=env)
    if rc == 0:
        return

    # 2) If on Windows and MSVC linker caused the failure, auto-retry with GNU target
    if os.name == "nt":
        combined = f"{out or ''}\n{err or ''}".lower()
        if "link.exe" in combined or "msvc" in combined:
            _print("[INFO] Rust MSVC build failed. Retrying with GNU target...", verbose)

            # Ensure GNU target installed (idempotent)
            run_cmd(["rustup", "target", "add", "x86_64-pc-windows-gnu"], ROOT, verbose, env=env)

            gnucmd = base + ["--target", "x86_64-pc-windows-gnu"]
            rc2, out2, err2 = run_cmd(gnucmd, ROOT, verbose, env=env)
            if rc2 == 0:
                return

            # Helpful guidance for PATH/GCC issues
            sys.stderr.write(out2 or "")
            sys.stderr.write(err2 or "")
            raise RuntimeError(
                "Rust GNU build failed. Verify:\n"
                "  1) MinGW (gcc) is on PATH in this shell (e.g., C:\\MinGW_8.1.0\\MinGW\\bin)\n"
                "  2) `rustup target add x86_64-pc-windows-gnu` succeeded\n"
            )

    # Non-Windows or different failure: raise with the original output
    raise RuntimeError(f"Rust build failed:\n{out or ''}\n{err or ''}")


# C++ build configuration
LANG_CMDS = {
    "cpp": {
        "bin": ROOT / "runners/cpp/build/vehcfg_runner",
        "build": ["cmake", "-S", str(ROOT / "runners/cpp"), "-B", str(ROOT / "runners/cpp/build")],
        "make": ["cmake", "--build", str(ROOT / "runners/cpp/build"), "--config", "Release"],
    },
    "rust": {
        "bin": None,   # resolved dynamically, see resolve_rust_bin_verbose()
        "build": None, # handled by build_rust_with_fallback()
        "make": [],
    },
}

# Windows: append .exe for the C++ runner binary
if os.name == "nt":
    LANG_CMDS["cpp"]["bin"] = LANG_CMDS["cpp"]["bin"].with_suffix(".exe")


def run_for_lang(
    lang: str,
    out_dir: Path,
    no_build: bool,
    verbose: bool,
    rust_bin_override: Optional[str] = None,
) -> Path:
    """
    Build (unless skipped) and run the language runner to produce canonical JSON.
    Returns the path to <lang>.out.json in out_dir.
    """
    cfg = LANG_CMDS[lang]

    # Build step
    if not no_build:
        if lang == "rust":
            build_rust_with_fallback(verbose)
        else:
            if cfg["build"]:
                rc, out, err = run_cmd(cfg["build"], ROOT, verbose)
                if rc != 0:
                    raise RuntimeError(f"C++ configure failed:\n{out or ''}\n{err or ''}")
            if cfg["make"]:
                rc, out, err = run_cmd(cfg["make"], ROOT, verbose)
                if rc != 0:
                    raise RuntimeError(f"C++ build failed:\n{out or ''}\n{err or ''}")

    # Resolve runner binary
    if lang == "rust":
        bin_path = Path(rust_bin_override) if rust_bin_override else resolve_rust_bin_verbose(verbose)
    else:
        bin_path = cfg["bin"]

    if verbose:
        _print(f"[INFO] Using {lang} binary: {bin_path}", verbose)

    if not Path(bin_path).exists():
        raise FileNotFoundError(f"Could not find {lang} binary at: {bin_path}")

    # Run to produce canonical JSON
    out_file = out_dir / f"{lang}.out.json"
    rc, out, err = run_cmd([str(bin_path), "--out", str(out_file)], ROOT, verbose)
    if rc != 0:
        raise RuntimeError(f"{lang} runner failed:\n{out or ''}\n{err or ''}")
    return out_file


def main():
    ap = argparse.ArgumentParser(description="Cross-language consistency harness (C++ & Rust)")
    ap.add_argument("--langs", required=True, help="comma-separated languages, e.g., cpp,rust")
    ap.add_argument("--vectors", default="vectors",
                    help="(not used in this minimal PoC; runners emit application config)")
    ap.add_argument("--out", required=True, help="output directory for artifacts")
    ap.add_argument("--no-build", action="store_true", help="skip building; use existing binaries")
    ap.add_argument("--verbose", "-v", action="store_true", help="verbose build/run logs")
    ap.add_argument("--rust-bin", help="Full path to vehcfg_runner_rust(.exe); overrides auto-resolution")
    args = ap.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    lang_list = [x.strip() for x in args.langs.split(",") if x.strip()]
    if len(lang_list) < 2:
        print("Please specify at least two languages (e.g., --langs cpp,rust).", file=sys.stderr)
        sys.exit(2)

    produced = {}
    for lang in lang_list:
        of = run_for_lang(lang, out_dir, args.no_build, args.verbose, rust_bin_override=args.rust_bin)
        cj = canonicalize_json(Path(of).read_text(encoding="utf-8"))
        (out_dir / f"{lang}.canon.json").write_text(
            json.dumps(cj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        produced[lang] = cj

    # Compare the first two languages pairwise
    l1, l2 = lang_list[0], lang_list[1]
    diff = compare_json(produced[l1], produced[l2])
    write_report(out_dir, produced, diff)

    if diff.get("mismatch_count", 0) > 0:
        print("Mismatch detected. See out/summary.md", file=sys.stderr)
        sys.exit(1)

    print("All good. No mismatches.")


if __name__ == "__main__":
    main()