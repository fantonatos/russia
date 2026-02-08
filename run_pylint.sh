#!/bin/bash

# Configuration
RCFILE=".pylintrc"
TARGETS="src tests"

# Check if pylint is installed
if ! command -v pylint &> /dev/null; then
    echo "pylint could not be found. Please install it with: pip install pylint"
    exit 1
fi

echo "Running pylint on: $TARGETS"
echo "Using config: $RCFILE"

pylint --rcfile="$RCFILE" $TARGETS
