# Paper Figure Match

[简体中文](README.zh-CN.md) · [Download the skill](https://github.com/xingchuan0/paper-figure-match/releases/latest/download/paper-figure-match.zip) · [MIT](LICENSE)

A bilingual Codex skill for drawing research figures with side-by-side reference checks. 论文配图并排对照与迭代。

Keep the paper figure in the **left column** and render your own draft beside it at the same width. Codex inspects the differences, revises the editable source, then shows the new comparison.

![An audio-matching reference, a first draft of a spatial join and its revision, shown at equal widths](examples/side-by-side.png)

The reference uses two inputs, a shared arrow and a highlighted operation. The first draft has the right method but loses those cues. The revision brings them back with site markers and district boundaries. Both studies are fictional. All three [vector examples](examples/) are original to this repository.

## Install in Codex

Paste this into a Codex chat that has the skill installer.

```text
$skill-installer Install paper-figure-match from https://github.com/xingchuan0/paper-figure-match/tree/main/skills/paper-figure-match
```

For a manual install, extract the [skill ZIP](https://github.com/xingchuan0/paper-figure-match/releases/latest/download/paper-figure-match.zip). Copy the extracted `paper-figure-match` folder into **one** skills directory. Check that `SKILL.md` is directly inside that folder.

| Scope | Final file |
| --- | --- |
| Your account, macOS or Linux | `~/.agents/skills/paper-figure-match/SKILL.md` |
| Your account, Windows | `%USERPROFILE%\.agents\skills\paper-figure-match\SKILL.md` |
| One project | `<project>/.agents/skills/paper-figure-match/SKILL.md` |

Choose one location to avoid duplicate entries. Start a new chat and type `$paper-figure-match`. If it does not appear, restart Codex. See [OpenAI’s skills guide](https://developers.openai.com/codex/skills/) for discovery and installation.

## First use

Attach the reference PDF or image and your own method description, data or existing draft. Mention the figure number if you know it. Codex needs access to the content it should draw.

```text
$paper-figure-match Use Fig. 2 on PDF page 4 of reference.pdf for style.
Use methods.md for the actual modules and arrows. Draw one editable
PowerPoint figure for a 178 mm spread. Keep the paper figure on the left
and my draft on the right. Inspect that comparison, revise the source,
and show me the final comparison beside links to the clean PPTX and PDF.
```

You can also try the [sample task](examples/task.md) without a private paper. The examples come with the [full repository ZIP](https://github.com/xingchuan0/paper-figure-match/archive/refs/heads/main.zip). Open its extracted root directory in Codex and use the prompt below.

```text
$paper-figure-match Use examples/reference.pdf for style. Redraw
examples/draft.pdf from the description in examples/task.md.
Keep the reference and draft unchanged. Make a new editable drawing
and show the reference, first draft and revision in one comparison.
```

## Useful follow-ups

| Goal | Prompt |
| --- | --- |
| Fix a vague mismatch | “Keep the original on the left. Tell me the two biggest differences in layout and icon density, correct them, then show the new proof.” |
| Refine typography | “Lock the geometry, colors and content. Try two label fonts, use monospace for SQL and compare the paper, A and B in three columns.” |
| Combine panels | “Keep panels (a)–(d) independent. Give the plot more room. Match by function and keep the original figure numbers visible on the review pages.” |
| Review only | “Compare these files at the same width. Flag missing labels, changed data and style differences. Do not edit the sources.” |

A typical handoff includes a clean drawing in the requested format and a separate review containing the reference. PowerPoint, SVG, PDF and other authoring options depend on the tools available to your agent. Ask for **native editable objects** if you will revise the figure in PowerPoint. The reviews can be shared separately from publication files.

## Try the comparison tool directly

The optional [Python helper](skills/paper-figure-match/scripts/compare.py) creates **review sheets** from existing renders. Codex handles the drawing and visual critique. From the repository root, with [uv](https://docs.astral.sh/uv/) installed, run

```sh
uv run skills/paper-figure-match/scripts/compare.py --plan examples/plan.json --width 800 -o outputs/review.png
```

Or use Python 3.10+ in a virtual environment.

```sh
python -m pip install "Pillow>=10.4" "pypdfium2>=4.30"
python skills/paper-figure-match/scripts/compare.py examples/reference.pdf examples/draft.pdf examples/revised.pdf --labels "Reference" "First draft" "Revised" -o outputs/review.pdf
```

Use `--grid --page 4` to locate a region on a PDF, then `--crop` to take that region from the original. Use a [JSON plan](examples/plan.json) for multiple pages or panels. PNG stacks the rows. PDF gives one raster comparison per page. Export a PPTX or SVG to PDF or PNG before passing it to the helper. [Full command guide](skills/paper-figure-match/references/compare.md).

## Boundaries and verification

- A style reference guides visual choices. Your sources determine the claims, values and arrows. The skill does not infer scientific validity from a similar appearance.
- The script reads local files. Package installation can access the network. The skill does not upload papers, grant rights to reuse source artwork or publish on your behalf. Review the sharing permissions before distributing comparisons.
- The clean figure and the comparison serve different purposes. An image-only comparison does not demonstrate that its source is editable.
- To run the [tests](tests/), install the helper dependencies above and run `python -m unittest discover -s tests -v`. To regenerate the example PDFs, run `uv run examples/draw.py`.

[Skill instructions](skills/paper-figure-match/SKILL.md) · [Visual review guide](skills/paper-figure-match/references/visual-review.md) · [MIT license](LICENSE)
