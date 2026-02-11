# ✅ **Updated `README.md` (Final Version)**

### *Cross-Language Config Consistency Harness (C++ / Rust)*

### *Canonical JSON comparison working*

***

## 📌 **Overview**

This project validates that **application‑generated configuration data** remains **consistent across languages** (C++ & Rust).

The harness:

1.  Builds (or uses existing) runners for **C++** and **Rust**
2.  Runs them to produce **canonical JSON**
3.  Compares the canonical outputs
4.  Reports mismatches in `out/summary.md`

This ensures **cross‑language deterministic behavior**, a key requirement for *Challenge 10*.

***

# 🗂 Project Structure

    crosslang-config-harness/
    │
    ├── schema/                    # JSON schema for the config
    ├── configs/                   # Application config inputs
    ├── generated/                 # Auto-generated C++ and Rust application code
    │   ├── cpp/
    │   └── rust/
    │
    ├── runners/
    │   ├── cpp/                   # C++ runner app (serializes config to JSON)
    │   └── rust/                  # Rust runner app (serializes config to JSON)
    │
    ├── harness/
    │   ├── cli.py                 # Main orchestration script
    │   ├── canonicalize.py        # Canonical JSON sorting
    │   ├── compare.py             # Deep structural diff
    │   └── report.py              # Markdown report generator
    │
    └── vectors/                   # (Reserved for future test vectors)

***

# ⚙️ **Prerequisites**

### **Required on Windows (MinGW path)**

    Rust (rustup)
    C++ compiler (MinGW/ GCC)
    Python 3.10+
    CMake 3.16+

Add your MinGW bin path:

```bat
set PATH=C:\MinGW_8.1.0\MinGW\bin;%PATH%
```

Install GNU Rust target (required if MSVC linker isn't available):

```bat
rustup target add x86_64-pc-windows-gnu
```

***

# 🛠 **Step 1 — Generate Application Code (C++ & Rust)**

```bat
python tools\codegen\generate_from_jsonschema.py ^
  --schema schema\vehicle.schema.json ^
  --config configs\vehicle_ST_X1.json ^
  --out-cpp generated\cpp ^
  --out-rust generated\rust
```

Copy Rust application module into runner:

```bat
copy /Y generated\rust\src\vehicle_config.rs runners\rust\src\vehicle_config.rs
```

***

# 🧱 **Step 2 — Build the Runners**

### **Build C++ runner**

```bat
rmdir /s /q runners\cpp\build
cmake -S runners\cpp -B runners\cpp\build -G "MinGW Makefiles"
cmake --build runners\cpp\build --config Release
```

### **Build Rust runner**

Two ways depending on your toolchain:

#### **If MSVC toolchain is available**

```bat
cargo build --manifest-path runners\rust\Cargo.toml --release
```

#### **If MSVC linker is missing → USE GNU target**

```bat
cargo build --manifest-path runners\rust\Cargo.toml --release --target x86_64-pc-windows-gnu
```

Rust exe output example:

    target\x86_64-pc-windows-gnu\release\vehcfg_runner_rust.exe

***

# 🚀 **Step 3 — Run the Harness (Compare C++ vs Rust)**

### ✅ **Standard run (build → run → compare → report)**

```bat
python harness\cli.py --langs cpp,rust --vectors vectors --out out -v
```

### 🟡 **Skip rebuild (use existing .exe files)**

```bat
python harness\cli.py --langs cpp,rust --vectors vectors --out out --no-build -v
```

### 🔵 **Specify Rust exe manually (recommended on Windows)**

```bat
python harness\cli.py --langs cpp,rust --vectors vectors --out out --no-build -v ^
  --rust-bin "D:\Work\...\target\x86_64-pc-windows-gnu\release\vehcfg_runner_rust.exe"
```

***

# 📤 **Outputs**

After running the harness, you will get:

    out/
     ├── cpp.out.json           # Raw JSON from C++ runner
     ├── rust.out.json          # Raw JSON from Rust runner
     ├── cpp.canon.json         # Canonicalized JSON (sorted keys)
     ├── rust.canon.json        # Canonicalized JSON
     ├── summary.md             # Comparison report
     └── diff.json              # Raw diff info

### Example `summary.md`:

*   ✔️ Matched outputs → "All good. No mismatches."
*   ❌ Mismatched fields → Differences listed and highlighted.

***

# 🔍 **What `--vectors` Does Today**

Currently, **`vectors` is parsed but not used**.  
Future extension: iterate over multiple JSON input vectors (happy, boundary, negative).

Today’s pipeline is:

> **Generated config → C++ JSON → canonical JSON**  
> **Generated config → Rust JSON → canonical JSON**  
> **Compare canonical outputs**

***

# 🧪 Troubleshooting Tips

If Rust binary cannot be found:

1.  Ensure MinGW path is in PATH
2.  Ensure GNU target installed:
    ```bat
    rustup target add x86_64-pc-windows-gnu
    ```
3.  Try manual GNU build:
    ```bat
    cargo build --manifest-path runners\rust\Cargo.toml --release --target x86_64-pc-windows-gnu
    ```
4.  Use explicit override:
    ```bat
    --rust-bin "<path to exe>"
    ```

If Python is using wrong `cli.py`:

```bat
python -c "import inspect, harness.cli as c; print(inspect.getsourcefile(c))"
```

Clear caches:

```bat
rmdir /s /q harness\__pycache__
```

***

# 🎉 Summary

You now have:

*   Working C++ ↔ Rust **canonical JSON comparison**
*   Script that **auto-falls back to GNU** when MSVC tools are missing
*   Canonical JSON output that **matches across languages**
*   Clean README with all **required commands**
*   A harness ready for full Challenge‑10 vector expansion
