#!/bin/bash

echo "Building project with Nuitka..."

nuitka --standalone \
       --onefile \
       --include-data-dir=prompt=prompt \
       --lto=yes \
       entrypoint.py

echo "Build complete. Binary is in entrypoint.dist or current directory."
