#!/bin/bash
set -e

# Create a build directory
rm -rf build_dist
mkdir -p build_dist

# Install dependencies into build_dist
pip install -r requirements.txt --target build_dist

# Copy source code into build_dist
cp -r src build_dist/
# touch build_dist/__init__.py # ensure top level is package? No.

# Create a __main__.py entry point
cat <<EOF > build_dist/__main__.py
import sys
import os

# Ensure we can import from src
sys.path.append(os.path.dirname(__file__))

from src.main import main

if __name__ == "__main__":
    main()
EOF

# Create the .pyz file
python3 -m zipapp build_dist -o russian_bench.pyz -p "/usr/bin/env python3"

# Clean up
rm -rf build_dist

echo "Build complete: russian_bench.pyz"
chmod +x russian_bench.pyz
