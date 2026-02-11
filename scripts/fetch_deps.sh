
#!/usr/bin/env bash
set -euo pipefail
mkdir -p runners/third_party
cd runners/third_party
# You may place nlohmann/json.hpp here if you prefer to use it in the C++ runner.
echo "Place your header-only JSON library here if desired (optional)."
