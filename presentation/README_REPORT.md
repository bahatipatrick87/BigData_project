To build the LaTeX report:

1. Ensure `pdflatex` is installed (TeX Live or MacTeX).
2. From the repository root run:

```bash
cd presentation
./compile_report.sh
```

The generated PDF will be `presentation/report.pdf`.

Notes:
- The report references images in `presentation/assets/` and code files in `processor/`.
- If any images are missing, run `presentation/generate_pptx.py` to regenerate visuals first.
