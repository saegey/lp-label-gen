#!/usr/bin/env python3
"""
Generate LP label sheets on US Letter (8.5" x 11") across multiple pages as SVG.

Label size: 1.5" x 0.75"
Range: default 1..400
Variants (each generates multiple pages):
  1) text + border   -> *_text_border_p001.svg ... etc
  2) numbers only    -> *_numbers_only_p001.svg ...
  3) borders only    -> *_borders_only_p001.svg ...

Requires:
  pip install svgwrite

Font:
  Uses "PT Mono" with font-weight 500 (Medium). Ensure PT Mono is installed.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path
import svgwrite

PX_PER_IN = 96.0
LETTER_W_IN = 8.5
LETTER_H_IN = 11.0


def inch_to_px(x: float) -> float:
    return x * PX_PER_IN


def max_fit(usable: float, cell: float, gap: float) -> int:
    # n*cell + (n-1)*gap <= usable  => n <= (usable + gap) / (cell + gap)
    return max(1, int(math.floor((usable + gap) / (cell + gap))))


def compute_grid(page_w_in, page_h_in, margin_left_in, margin_right_in, margin_top_in, margin_bottom_in, label_w_in, label_h_in, gap_x_in, gap_y_in):
    usable_w = page_w_in - margin_left_in - margin_right_in
    usable_h = page_h_in - margin_top_in - margin_bottom_in
    if usable_w <= 0 or usable_h <= 0:
        raise ValueError("Margins too large for the page size.")

    cols = max_fit(usable_w, label_w_in, gap_x_in)
    rows = max_fit(usable_h, label_h_in, gap_y_in)
    per_page = cols * rows
    return cols, rows, per_page


def grid_origin_px(cols, rows, page_w_in, page_h_in, margin_left_in, margin_right_in, margin_top_in, margin_bottom_in, label_w_in, label_h_in, gap_x_in, gap_y_in):
    usable_w_in = page_w_in - margin_left_in - margin_right_in
    usable_h_in = page_h_in - margin_top_in - margin_bottom_in
    grid_w_in = cols * label_w_in + (cols - 1) * gap_x_in
    grid_h_in = rows * label_h_in + (rows - 1) * gap_y_in

    x0_in = margin_left_in + (usable_w_in - grid_w_in) / 2
    y0_in = margin_top_in + (usable_h_in - grid_h_in) / 2
    return inch_to_px(x0_in), inch_to_px(y0_in)


def draw_page(
    out_path: Path,
    *,
    numbers: list[int],
    cols: int,
    rows: int,
    label_w_in: float,
    label_h_in: float,
    page_w_in: float,
    page_h_in: float,
    margin_left_in: float,
    margin_right_in: float,
    margin_top_in: float,
    margin_bottom_in: float,
    gap_x_in: float,
    gap_y_in: float,
    prefix: str,
    include_prefix: bool,
    draw_text: bool,
    draw_border: bool,
    border_px: int,
    font_family: str,
    font_weight: str,
    font_size_px: int,
):
    page_w_px = inch_to_px(page_w_in)
    page_h_px = inch_to_px(page_h_in)
    label_w_px = inch_to_px(label_w_in)
    label_h_px = inch_to_px(label_h_in)
    gap_x_px = inch_to_px(gap_x_in)
    gap_y_px = inch_to_px(gap_y_in)

    x0_px, y0_px = grid_origin_px(
        cols,
        rows,
        page_w_in,
        page_h_in,
        margin_left_in,
        margin_right_in,
        margin_top_in,
        margin_bottom_in,
        label_w_in,
        label_h_in,
        gap_x_in,
        gap_y_in,
    )

    dwg = svgwrite.Drawing(
        filename=str(out_path),
        size=(f"{page_w_px}px", f"{page_h_px}px"),
        profile="full",
    )

    # White background
    dwg.add(dwg.rect(insert=(0, 0), size=(page_w_px, page_h_px), fill="white", stroke="none"))

    for idx, n in enumerate(numbers):
        r = idx // cols
        c = idx % cols
        if r >= rows:
            break

        x = x0_px + c * (label_w_px + gap_x_px)
        y = y0_px + r * (label_h_px + gap_y_px)

        if draw_border:
            dwg.add(
                dwg.rect(
                    insert=(x, y),
                    size=(label_w_px, label_h_px),
                    fill="white",
                    stroke="black",
                    stroke_width=border_px,
                    shape_rendering="crispEdges",
                )
            )

        if draw_text:
            num = f"{n:03d}"
            txt = (f"{prefix}{num}" if include_prefix else num).upper()

            # Baseline tweak for visual center
            text_x = x + label_w_px / 2
            text_y = y + label_h_px / 2 + font_size_px * 0.35

            dwg.add(
                dwg.text(
                    txt,
                    insert=(text_x, text_y),
                    text_anchor="middle",
                    font_family=font_family,
                    font_size=font_size_px,
                    font_weight=font_weight,
                    fill="black",
                )
            )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    dwg.save()
    print(f"Wrote: {out_path}")


def chunked(seq, size):
    for i in range(0, len(seq), size):
        yield seq[i:i + size]


def generate_variant_pages(
    outdir: Path,
    basename: str,
    variant: str,
    numbers: list[int],
    cols: int,
    rows: int,
    per_page: int,
    *,
    label_w_in: float,
    label_h_in: float,
    margin_left_in: float,
    margin_right_in: float,
    margin_top_in: float,
    margin_bottom_in: float,
    gap_x_in: float,
    gap_y_in: float,
    prefix: str,
    include_prefix: bool,
    draw_text: bool,
    draw_border: bool,
    border_px: int,
    font_family: str,
    font_weight: str,
    font_size_px: int,
):
    pages = list(chunked(numbers, per_page))
    total_pages = len(pages)

    for pi, page_nums in enumerate(pages, start=1):
        out_path = outdir / f"{basename}_{variant}_p{pi:03d}.svg"
        draw_page(
            out_path,
            numbers=page_nums,
            cols=cols,
            rows=rows,
            label_w_in=label_w_in,
            label_h_in=label_h_in,
            page_w_in=LETTER_W_IN,
            page_h_in=LETTER_H_IN,
            margin_left_in=margin_left_in,
            margin_right_in=margin_right_in,
            margin_top_in=margin_top_in,
            margin_bottom_in=margin_bottom_in,
            gap_x_in=gap_x_in,
            gap_y_in=gap_y_in,
            prefix=prefix,
            include_prefix=include_prefix,
            draw_text=draw_text,
            draw_border=draw_border,
            border_px=border_px,
            font_family=font_family,
            font_weight=font_weight,
            font_size_px=font_size_px,
        )

    print(f"{variant}: {total_pages} page(s), {per_page} labels/page (grid {cols}x{rows})")


def main():
    ap = argparse.ArgumentParser(description="Generate LP label sheets on Letter as multi-page SVGs.")
    ap.add_argument("--outdir", default="output")
    ap.add_argument("--basename", default="lp_labels_letter")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=400)
    ap.add_argument("--prefix", default="LP-")

    ap.add_argument("--label-w", type=float, default=1.5)
    ap.add_argument("--label-h", type=float, default=0.75)

    ap.add_argument("--margin", type=float, default=0.25, help="Uniform margin (inches) used as default for all sides")
    ap.add_argument("--margin-left", type=float, help="Overrides left margin (inches)")
    ap.add_argument("--margin-right", type=float, help="Overrides right margin (inches)")
    ap.add_argument("--margin-top", type=float, help="Overrides top margin (inches)")
    ap.add_argument("--margin-bottom", type=float, help="Overrides bottom margin (inches)")
    ap.add_argument("--gap-x", type=float, default=0.0)
    ap.add_argument("--gap-y", type=float, default=0.0)

    ap.add_argument("--font-family", default="Noto Sans Mono")
    ap.add_argument("--font-weight", default="500")  # Medium-ish
    ap.add_argument("--font-size", type=int, default=20)
    ap.add_argument("--border-px", type=int, default=1)

    args = ap.parse_args()

    if args.start <= 0 or args.end < args.start:
        raise SystemExit("start/end must be positive and end must be >= start.")

    nums = list(range(args.start, args.end + 1))

    # Allow per-side overrides; fall back to the uniform margin value.
    margin_left = args.margin_left if args.margin_left is not None else args.margin
    margin_right = args.margin_right if args.margin_right is not None else args.margin
    margin_top = args.margin_top if args.margin_top is not None else args.margin
    margin_bottom = args.margin_bottom if args.margin_bottom is not None else args.margin

    cols, rows, per_page = compute_grid(
        LETTER_W_IN, LETTER_H_IN,
        margin_left, margin_right, margin_top, margin_bottom,
        args.label_w, args.label_h,
        args.gap_x, args.gap_y
    )

    outdir = Path(args.outdir)

    # 1) text + border
    generate_variant_pages(
        outdir, args.basename, "text_border",
        nums, cols, rows, per_page,
        label_w_in=args.label_w,
        label_h_in=args.label_h,
        margin_left_in=margin_left,
        margin_right_in=margin_right,
        margin_top_in=margin_top,
        margin_bottom_in=margin_bottom,
        gap_x_in=args.gap_x,
        gap_y_in=args.gap_y,
        prefix=args.prefix,
        include_prefix=True,
        draw_text=True,
        draw_border=True,
        border_px=args.border_px,
        font_family=args.font_family,
        font_weight=args.font_weight,
        font_size_px=args.font_size,
    )

    # 2) numbers only
    generate_variant_pages(
        outdir, args.basename, "numbers_only",
        nums, cols, rows, per_page,
        label_w_in=args.label_w,
        label_h_in=args.label_h,
        margin_left_in=margin_left,
        margin_right_in=margin_right,
        margin_top_in=margin_top,
        margin_bottom_in=margin_bottom,
        gap_x_in=args.gap_x,
        gap_y_in=args.gap_y,
        prefix=args.prefix,
        include_prefix=True,
        draw_text=True,
        draw_border=False,
        border_px=args.border_px,
        font_family=args.font_family,
        font_weight=args.font_weight,
        font_size_px=args.font_size,
    )

    # 3) borders only
    generate_variant_pages(
        outdir, args.basename, "borders_only",
        nums, cols, rows, per_page,
        label_w_in=args.label_w,
        label_h_in=args.label_h,
        margin_left_in=margin_left,
        margin_right_in=margin_right,
        margin_top_in=margin_top,
        margin_bottom_in=margin_bottom,
        gap_x_in=args.gap_x,
        gap_y_in=args.gap_y,
        prefix=args.prefix,
        include_prefix=True,
        draw_text=False,
        draw_border=True,
        border_px=args.border_px,
        font_family=args.font_family,
        font_weight=args.font_weight,
        font_size_px=args.font_size,
    )


if __name__ == "__main__":
    main()
