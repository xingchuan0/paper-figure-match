#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10.4", "pypdfium2>=4.30"]
# ///
"""Build local, equal-width review sheets from paper figures and candidate renders."""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:
    raise SystemExit("Install Pillow or run this file with uv run.") from None

FULL = (0.0, 0.0, 1.0, 1.0)
MAX_PIXELS = 60_000_000
INK = "#18252E"
RULE = "#C6D1D5"


def region(value):
    if not isinstance(value, (tuple, list)) or len(value) != 4:
        raise ValueError("crop requires four numbers: left top right bottom")
    if any(isinstance(n, bool) or not isinstance(n, (int, float)) for n in value):
        raise ValueError("crop positions must be numbers")
    left, top, right, bottom = value
    if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
        raise ValueError("crop must have 0 <= left < right <= 1 and 0 <= top < bottom <= 1")
    return tuple(value)


@dataclass(frozen=True)
class Panel:
    path: Path
    label: str
    page: int = 1
    crop: tuple = FULL

    def __post_init__(self):
        if not self.path.is_file():
            raise ValueError(f"File not found: {self.path}")
        if type(self.page) is not int or self.page < 1:
            raise ValueError("PDF page numbers start at 1")
        if self.path.suffix.lower() != ".pdf" and self.page != 1:
            raise ValueError("Only PDFs accept a page number other than 1")
        if (
            not isinstance(self.label, str)
            or not self.label.strip()
            or any(not c.isprintable() for c in self.label)
        ):
            raise ValueError("Use a nonempty, single-line label")
        region(self.crop)


def load_plan(path):
    """Each row is a reference followed by one or more named candidates."""
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, list) or not data:
        raise ValueError("The plan must be a nonempty JSON array of rows")
    rows = []
    for index, row in enumerate(data, 1):
        if not isinstance(row, list) or len(row) < 2:
            raise ValueError(f"Row {index} needs a reference and at least one candidate")
        panels = []
        for spec in row:
            if not isinstance(spec, dict) or not isinstance(spec.get("file"), str):
                raise ValueError(f"Each panel in row {index} needs a file")
            if set(spec) - {"file", "label", "page", "crop"}:
                raise ValueError(f"Unknown panel field in row {index}")
            panels.append(
                Panel(
                    (path.parent / spec["file"]).resolve(),
                    spec.get("label"),
                    spec.get("page", 1),
                    region(spec.get("crop", FULL)),
                )
            )
        rows.append(panels)
    return rows


def check_size(width, height):
    if min(width, height) <= 0 or width * height > MAX_PIXELS or max(width, height) > 60000:
        raise ValueError(
            f"Invalid or excessive canvas ({width} x {height}). Use a smaller --width or split the proof."
        )


def pdf_image(panel, width):
    try:
        import pypdfium2 as pdf
    except ImportError:
        raise ValueError("PDF input requires pypdfium2. Install it or use uv run.") from None
    try:
        with closing(pdf.PdfDocument(panel.path)) as document:
            if panel.page > len(document):
                raise ValueError(
                    f"Page {panel.page} outside 1–{len(document)} in {panel.path.name}"
                )
            with closing(document[panel.page - 1]) as page:
                w, h = page.get_size()
                x0, y0, x1, y1 = panel.crop
                if min(w, h) <= 0:
                    raise ValueError("Empty PDF page")
                # Render only the requested rectangle, including vector text and arrows.
                target_height = round(width * h * (y1 - y0) / (w * (x1 - x0)))
                check_size(width, target_height)
                scale = (width + 2) / ((x1 - x0) * w)
                if max(w, h) * scale > 1_000_000:
                    raise ValueError("Crop too small for a stable PDF render")
                check_size(width + 3, math.ceil((y1 - y0) * h * scale) + 1)
                crop = (x0 * w, (1 - y1) * h, (1 - x1) * w, y0 * h)
                with closing(page.render(scale=scale, crop=crop, rev_byteorder=True)) as bitmap:
                    # PDFium rounds page and crop edges separately to pixels.
                    # Preserve the original page ratio instead of the rounded bitmap ratio.
                    return (
                        bitmap.to_pil()
                        .convert("RGB")
                        .resize((width, target_height), Image.Resampling.LANCZOS)
                    )
    except pdf.PdfiumError as exc:
        raise ValueError(f"Cannot render {panel.path.name}: {exc}") from exc


def render(panel, width):
    if panel.path.suffix.lower() == ".pdf":
        return pdf_image(panel, width)
    else:
        with Image.open(panel.path, formats=["PNG", "JPEG", "WEBP"]) as src:
            check_size(*src.size)
            img = ImageOps.exif_transpose(src)
            w, h = img.size
            rect = [round(z * size) for z, size in zip(panel.crop, (w, h, w, h), strict=True)]
            check_size(rect[2] - rect[0], rect[3] - rect[1])
            tile = img.crop(rect).convert("RGBA")
            image = Image.new("RGB", tile.size, "white")
            image.paste(tile, mask=tile.getchannel("A"))
        if image.width < width:
            print(
                f"Note: enlarging {panel.path.name} from {image.width} to {width} px. "
                "Use a higher-resolution source for stroke review.",
                file=sys.stderr,
            )
    height = round(width * image.height / image.width)
    check_size(width, height)
    return image.resize((width, height), Image.Resampling.LANCZOS)


def select_font(labels, size, custom=None):
    if custom:
        return ImageFont.truetype(str(custom), size)
    cjk = any(ord(char) > 0x2FFF for label in labels for char in label)
    if cjk:
        paths = [
            "msyh.ttc",
            "NotoSansSC-VF.ttf",
            "PingFang.ttc",
            "Hiragino Sans GB.ttc",
            "NotoSansCJK-Regular.ttc",
            "NotoSansSC-Regular.otf",
            "wqy-zenhei.ttc",
        ]
    else:
        paths = ["arial.ttf", "Arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"]
    for candidate in paths:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    if cjk:
        raise ValueError("No CJK font found. Use --font with a local Chinese font file.")
    return ImageFont.load_default(size=size)


def label_at(draw, xy, text, font, max_width=None):
    x, y = xy
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    if max_width and right - left > max_width:
        raise ValueError(f"Label too wide: {text!r}. Shorten it or increase --width.")
    draw.text((x - (right + left) / 2, y - (top + bottom) / 2), text, fill=INK, font=font)


def sheet(row, width, custom_font=None):
    gutter, margin, heading = round(width * 0.044), round(width * 0.035), round(width * 0.081)
    total = 2 * margin + len(row) * width + (len(row) - 1) * gutter
    check_size(total, heading + margin)
    tiles = []
    height = 0
    for panel in row:
        img = render(panel, width)
        height = max(height, img.height)
        check_size(total, heading + height + margin)
        tiles.append(img)
    canvas = Image.new("RGB", (total, heading + height + margin), "white")
    draw = ImageDraw.Draw(canvas)
    font = select_font([p.label for p in row], max(14, round(width * 0.031)), custom_font)
    for i, (panel, img) in enumerate(zip(row, tiles, strict=True)):
        x = margin + i * (width + gutter)
        if i:
            sep = x - gutter // 2
            draw.line(
                (sep, heading // 4, sep, canvas.height - margin // 2),
                fill=RULE,
                width=max(1, width // 720),
            )
        label_at(draw, (x + width / 2, heading / 2), panel.label, font, width)
        canvas.paste(img, (x, heading + (height - img.height) // 2))
    return canvas


def grid(panel, width):
    """Show normalized coordinates against the displayed orientation of a page."""
    tile = render(panel, width)
    pad = max(27, round(width * 0.04))
    check_size(width + pad * 2, tile.height + pad * 2)
    out = Image.new("RGB", (width + 2 * pad, tile.height + 2 * pad), "white")
    out.paste(tile, (pad, pad))
    draw = ImageDraw.Draw(out, "RGBA")
    font = select_font(["0.5"], max(12, round(width * 0.016)))
    for i in range(11):
        label = f"{i / 10:.1f}"
        x = pad + round(i * (width - 1) / 10)
        y = pad + round(i * (tile.height - 1) / 10)
        draw.line(
            (x, pad, x, pad + tile.height), fill=(0, 102, 169, 130), width=max(1, width // 800)
        )
        draw.line((pad, y, pad + width, y), fill=(0, 102, 169, 130), width=max(1, width // 800))
        for point in [
            (x, pad / 2),
            (x, out.height - pad / 2),
            (pad / 2, y),
            (out.width - pad / 2, y),
        ]:
            label_at(draw, point, label, font)
    return out


def stack(pages, width):
    if len(pages) == 1:
        return pages[0]
    gap = round(width * 0.03)
    w = max(p.width for p in pages)
    h = sum(p.height for p in pages) + gap * (len(pages) - 1)
    check_size(w, h)
    out = Image.new(pages[0].mode, (w, h), "white")
    draw = ImageDraw.Draw(out)
    y = 0
    for page in pages:
        if y:
            draw.line(
                (gap, y - gap // 2, w - gap, y - gap // 2),
                fill=207 if out.mode == "L" else RULE,
                width=max(1, width // 720),
            )
        out.paste(page, ((w - page.width) // 2, y))
        y += page.height + gap
    return out


def write_proof(pages, destination, width, force):
    """Stage locally so a failed encode cannot leave a partial proof."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    suffix = destination.suffix.lower()
    with tempfile.NamedTemporaryFile(dir=destination.parent, suffix=suffix, delete=False) as tmp:
        temp = Path(tmp.name)
    try:
        if suffix == ".png":
            stack(pages, width).save(temp, format="PNG")
        else:
            pages[0].save(
                temp,
                format="PDF",
                resolution=144,
                quality=97,
                subsampling=0,
                save_all=True,
                append_images=pages[1:],
                title="Figure comparison",
            )
        if force:
            os.replace(temp, destination)
        else:
            # Publish without overwriting a competing writer's file.
            try:
                os.link(temp, destination)
            except FileExistsError:
                raise
            except OSError:
                import shutil

                with temp.open("rb") as source, destination.open("xb") as target:
                    shutil.copyfileobj(source, target)
    finally:
        temp.unlink(missing_ok=True)


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", nargs="*", type=Path, help="reference first, then one or more renders")
    p.add_argument("--plan", type=Path, help="local JSON rows with file, label, page and crop")
    p.add_argument("--page", type=int, help="one-based page of the reference PDF (default 1)")
    p.add_argument(
        "--crop",
        type=float,
        nargs=4,
        metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"),
        help="reference region in fractions of the displayed page from the top left",
    )
    p.add_argument("--labels", nargs="+", help="one label per file, including the reference")
    p.add_argument(
        "--width", type=int, default=1000, help="width of each column in pixels (default 1000)"
    )
    p.add_argument("--font", type=Path, help="font for column labels, such as a CJK .ttf or .ttc")
    p.add_argument(
        "--grid", action="store_true", help="render a single page with a crop locator grid"
    )
    p.add_argument("--gray", action="store_true", help="grayscale review")
    p.add_argument(
        "--force", action="store_true", help="replace an existing output, never a named input"
    )
    p.add_argument("-o", "--output", type=Path, required=True, help="review PNG or PDF")
    args = p.parse_args(argv)
    if args.output.suffix.lower() not in (".png", ".pdf"):
        p.error("Output must end in .png or .pdf")
    if not 320 <= args.width <= 4096:
        p.error("Use a column width between 320 and 4096 pixels")
    if args.plan:
        if args.files or args.page is not None or args.crop or args.labels or args.grid:
            p.error("Use --plan by itself to specify files, pages, labels and crops")
    elif args.grid:
        if len(args.files) != 1 or args.labels or args.crop or args.gray:
            p.error("--grid needs one input, optionally with --page or --width")
    elif len(args.files) < 2:
        p.error("Provide a reference and a draft, or use --grid or --plan")
    if args.labels and len(args.labels) != len(args.files):
        p.error("Provide exactly one label per input, including the reference")
    return args


def main(argv=None):
    args = parse_args(argv)
    if args.plan:
        rows = load_plan(args.plan)
    else:
        labels = args.labels or ["Reference", *(f"Draft {i}" for i in range(1, len(args.files)))]
        first = Panel(
            args.files[0],
            labels[0],
            args.page if args.page is not None else 1,
            region(args.crop or FULL),
        )
        rows = [
            [first, *(Panel(f, label) for f, label in zip(args.files[1:], labels[1:], strict=True))]
        ]

    inputs = {p.path.resolve() for r in rows for p in r}
    inputs.update(p.resolve() for p in (args.plan, args.font) if p)
    output = args.output
    if output.resolve() in inputs or (output.exists() and any(output.samefile(i) for i in inputs)):
        raise ValueError("Output cannot replace an input")
    if output.is_symlink():
        raise ValueError("Choose a non-symlink output path")
    if output.exists() and not args.force:
        raise ValueError(f"{output} exists. Choose a new file or use --force.")
    pages = []
    used = 0
    for row in rows:
        img = grid(row[0], args.width) if args.grid else sheet(row, args.width, args.font)
        used += img.width * img.height
        if used > MAX_PIXELS:
            raise ValueError("Review too large. Split the plan or reduce --width.")
        pages.append(ImageOps.grayscale(img) if args.gray else img)
    write_proof(pages, output, args.width, args.force)
    unit = "row" if len(pages) == 1 else "rows"
    print(f"Wrote {output} ({len(pages)} {unit}, {args.width} px per column)")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, Image.DecompressionBombError) as error:
        print(f"compare.py: {error}", file=sys.stderr)
        raise SystemExit(2) from None
