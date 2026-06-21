#!/bin/bash
set -e
cd "$(dirname "$0")"
printf "Running unit tests...\n"
python -m unittest discover tests
printf "All tests passed.\n"