# LP Label Generator (US Letter)

Python script that produces multi-page SVG sheets of small LP-style labels on 8.5" x 11" paper. It can render text+border, numbers-only, or borders-only variants using a configurable grid.

## Requirements
- Python 3.8+
- Install deps: `pip install -r requirements.txt` (currently only `svgwrite`)

## Quick start
```bash
python3 make_lp_labels_letter.py
```
SVGs are written to the `output/` directory by default.

## Example (your provided settings)
```bash
python3 make_lp_labels_letter.py \
  --label-w 1.0 \
  --label-h 0.5 \
  --margin-left 1 \
  --margin-right 1 \
  --margin-top 1 \
  --margin-bottom 2.5 \
  --end 400
```

## Common options
- `--start / --end` range of numeric labels (default 1..400)
- `--prefix` string prepended to numbers (default `LP-`; used in text and numbers-only variants)
- `--label-w / --label-h` label size in inches (default 1.5 x 0.75)
- `--margin` uniform margin fallback (default 0.25")
- `--margin-left/--margin-right/--margin-top/--margin-bottom` per-side overrides
- `--gap-x / --gap-y` horizontal/vertical gaps between labels (inches; default 0)
- `--font-family / --font-weight / --font-size` typography (defaults: `Noto Sans Mono`, weight 500, size 20px)
- `--border-px` stroke width for borders (default 1)
- `--outdir` output directory (default `output`)
- `--basename` output filename prefix (default `lp_labels_letter`)

## Outputs
For each requested page, three SVG variants are generated:
- `*_text_border_p###.svg` — prefix+number text with borders
- `*_numbers_only_p###.svg` — prefix+number text without borders
- `*_borders_only_p###.svg` — borders only, no text

## Notes
- The script computes how many labels fit per page based on margins, label size, and gaps, centering the grid automatically.
- Ensure your chosen font is installed on the system rendering the SVGs, or specify another via `--font-family`.
