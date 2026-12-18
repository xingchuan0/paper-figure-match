# How to read a reference figure

Pick the checks relevant to the task. Keep the working notes small. Do not put this checklist on the artwork.

## Measure in context

| Inspect | Evidence to capture | Correction to try |
| --- | --- | --- |
| Structure | Where the eye enters, branches, rejoins and exits. Compare the widths of the main regions as fractions of the panel. | Move or resize the largest region first. Keep a loop only if the method actually retries or returns. |
| Density | Approximate count of labeled stages, symbols per stage, text lines and white gaps. | Replace redundant explanatory labels with aligned geometry. Preserve informative icons. Allocate more room to a plot than to a short process. |
| Connections | Direction, elbow positions, line weight and which relationships use dashes. | Route in clear lanes. Check each arrowhead at the point of arrival, especially at joins. Avoid letting a line pass through a word. |
| Typography | Compare a few shared words at equal rendered width. Separate captions, in-panel labels, code, variables and annotations. | Match apparent letter height and weight before picking another family. Use one variable at a time for variants. |
| Color | Sample flat areas away from antialiased edges. Record what each color means and where accents repeat. | Reuse the role mapping. If a new color is needed, keep similar lightness and saturation. Test in grayscale. |
| Icons | Note size relative to nearby type, outline versus fill, repetition, and whether a symbol is a node or an ornament. | Redraw a consistent set. When a user asks for a more formal style, first change line weight, corner radius and ornament. Keep the semantic cues. |
| Evidence | Axes, denominator, units, time window, projection, scale, missing values, uncertainty. | Compare with the original data. Use a schematic only when accurately identified. Keep assumptions out of measured results. |

A reference can illustrate a chain of three agents while the user's system calls one model. Preserve the three-column rhythm by showing verified inputs, the model and its output. Do not invent two agents. If the user asks to keep four existing panels, keep each panel identifiable even when their widths vary.

## Test the saved artifact

- For a source slide of width `W` points, printed at `M` millimetres, effective label size is `label_pt × (M × 72 / 25.4) / W`. Use the actual figure bounding box when margins are cropped. Check the venue requirements. No single size suits every journal.
- Compare a fresh render at publication width and in grayscale. Check code underscores, the tails of letters, minus signs, subscript position, CJK glyphs and the last legend label. Widen the crowded region before shrinking all text.
- For PPTX, reopen a copy in the target renderer. Move a panel, edit one label and, if relevant, inspect the chart workbook. A screenshot remains a screenshot after being placed inside a group. For PDF, check the page bounds, embedded fonts and whether the intended vector elements survived.
- Keep the source, clean export and review synchronized. If one version looks closer but another is easier to read, explain the tradeoff with a named feature in each. Never infer the font inside a flattened image solely from a PDF font list.
