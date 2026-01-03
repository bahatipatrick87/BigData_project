#!/usr/bin/env bash
# Compile the LaTeX report (run from repository root)
set -e
cd "$(dirname "$0")"
pdflatex -interaction=nonstopmode report.tex
pdflatex -interaction=nonstopmode report.tex
echo "Output: presentation/report.pdf"
