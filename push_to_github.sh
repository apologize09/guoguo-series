#!/usr/bin/env bash
set -e
git init -b main
git add .
git commit -m "feat: initialize Guoguo Series IP bible, V4.5 cast, 3.0 expressions, S01-S18 audio & EP01-EP06 docs"
git branch -M main
git remote remove origin 2>/dev/null || true
git remote add origin https://github.com/apologize09/guoguo-series.git
git push -u origin main
