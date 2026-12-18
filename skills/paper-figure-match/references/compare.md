# Local comparison helper

Use the script when you have a source image or paper and a render of your draft. It creates an image or a multipage PDF for **review**. It does not draw the candidate, edit a PPTX or produce the clean publication file. Use your figure editor for those operations.

Commands below assume the skill directory is the working directory. From elsewhere, replace `scripts/compare.py` with its path inside the installed skill. Keep the input and output paths relative to your own working directory. Use Python 3.10+ with Pillow 10.4+ and pypdfium2 4.30+ for PDF input. Alternatively run `uv run scripts/compare.py` with the embedded dependency metadata. The first run of uv may need to download packages. The helper opens local files only.

## Compare files

```sh
python scripts/compare.py reference.png draft.png revised.png --labels "Paper Fig. 2" "Draft" "Revised" -o review.png
```

The first file is the style reference. Add at least one candidate. Each column gets the same width and keeps its own aspect ratio. Use a high-resolution export of each candidate and inspect the output at full size. Export PPTX or SVG artwork as PDF or PNG first. Supported input formats are PDF, PNG, JPEG and WebP. Use `--gray` for a grayscale print check, and `--font` to supply a local TTF, TTC or OTF with the glyphs you need.

## Locate a PDF figure

```sh
python scripts/compare.py paper.pdf --grid --page 4 -o page-four.png
python scripts/compare.py paper.pdf draft.pdf --page 4 --crop 0.08 0.12 0.49 0.52 --labels "Fig. 2" "Candidate" -o pair.png
```

Use the grid only to choose the crop. The second command reads the unmarked original. Coordinates are fractions of the displayed page, in the order **left, top, right, bottom**, with the origin at the top left. Right and bottom are positions, not margins. The example coordinates are illustrative. Check that the selected rectangle contains all labels and arrowheads. In file mode, `--page` (one-based) and `--crop` apply only to the first file. A candidate PDF defaults to page 1.

## Compare multiple panels

A plan is a UTF-8 JSON array of rows. Each row starts with a reference and contains one or more candidates. Every panel has a local `file` and a short `label`. The optional `page` and `crop` apply per panel. Relative inputs resolve against the plan file. Output paths resolve against the working directory.

```json
[
  [
    {"file": "paper.pdf", "page": 2, "crop": [0.1, 0.12, 0.9, 0.52], "label": "Fig. 1"},
    {"file": "drawing.pdf", "page": 1, "crop": [0, 0, 0.5, 1], "label": "(a) Overview"}
  ],
  [
    {"file": "paper.pdf", "page": 5, "crop": [0.1, 0.1, 0.9, 0.5], "label": "Fig. 4"},
    {"file": "drawing.pdf", "page": 1, "crop": [0.5, 0, 1, 1], "label": "(b) Detail"}
  ]
]
```

```sh
python scripts/compare.py --plan review.json --width 1100 -o review.pdf
python scripts/compare.py --plan review.json --width 800 -o review.png
```

PNG stacks rows in one image. PDF puts each row on a separate page as a raster proof. Use `--width` to set each column's width (320–4096 px). For large inputs, lower the width or split the plan if the proof exceeds the 60-megapixel limit. Pass `--force` only to replace your own previous review. A new filename keeps both revisions.

## Inspect the result

Verify the original is in the first column of every row. Look for unequal white margins, a wrong PDF page, missing overlays and clipped labels before judging style. In the final message, show this review first when the user asks for a comparison and provide the clean figure separately.
