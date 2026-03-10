#!/usr/bin/env bash

# Operate in the directory where this file is located
cd $(dirname $0)

# Clean up existing lake manifest and packages
rm -f lake-manifest.json
rm -rf .lake

# Get the latest toolchain
curl -L https://raw.githubusercontent.com/leanprover-community/mathlib4/master/lean-toolchain -o lean-toolchain

# Initialize lake and get dependencies
lake init
lake update
# lake exe cache get
lake update -R
lake build
lake build Batteries
