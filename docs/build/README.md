# docs/build: scripts that make the figures, screenshots, report and PPT

Run from the project folder with the project's virtual environment active. Extra tools for these scripts only:

```
pip install matplotlib python-docx python-pptx playwright
playwright install chromium        # only for take_screenshots.py
```

| Step | Command | Output |
| --- | --- | --- |
| 1. Diagrams | `python docs/build/diag604.py` | `docs/figures/fig_*.png` (architecture, use case, ER, DFD 0/1, match score, flowchart) |
| 2. Screenshots | `python docs/build/take_screenshots.py` | `docs/screenshots/*.png` from a throw-away demo database |
| 2b. AI screenshots | `python docs/build/take_screenshots.py --with-ai` | also `roadmap.png` and `interview.png` (Ollama or Gemini must be running) |
| 3. Report | `python docs/build/build_report.py` | `docs/AI604_Launchpad_Report.docx` and `.pdf` (needs LibreOffice and poppler) |
| 4. PPT | `python docs/build/build_ppt604.py` | `docs/AI604_Launchpad_Presentation.pptx` |

- `diagram_kit.py` draws every shape and clips each arrow to the border of its box. `diag604.py` stops with an
  error if a line crosses a box, two boxes overlap or a label covers something, so a broken figure cannot be saved.
- `content.py` holds the report text. Write `{fig:key}` / `{tab:key}` to refer to a figure or table; the builder
  numbers them and fills the List of Figures and List of Tables. `{tests}` becomes the number of tests in `tests/`.
- `live.json` and `manual_tests.json` hold the results of the manual tests done with the real model.
- `assets/` has the college banner and seal and the cover-page template of the report.
