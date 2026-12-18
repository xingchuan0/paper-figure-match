# Paper Figure Match · 论文配图并排对照

[English](README.md) · [下载技能安装包](https://github.com/xingchuan0/paper-figure-match/releases/latest/download/paper-figure-match.zip) · [MIT 许可](LICENSE)

这是一个给 Codex 用的科研绘图技能。把你喜欢的论文图放在**左边**，把自己的草稿按相同宽度排在**右边**。先找出最明显的差异，改完源文件后再与同一张原图比较，直到风格和可读性都合适。

![左侧为鸟鸣识别参考图，中间为空间分析初稿，右侧为等宽对照后修订的版本](examples/side-by-side.zh-CN.png)

左图用两路输入、合流箭头和浅橙色模块说明信号匹配。中间的初稿把空间分析流程画对了，但没有体现参考图的层次。右图沿用左图的构图与配色，把声波和样本库换成采样点与行政区边界。[三张示例图](examples/)均为本仓库原创，内容为教学示意。

## 安装

把下面这句话复制到带有技能安装器的 Codex 对话中。

```text
$skill-installer 请从 https://github.com/xingchuan0/paper-figure-match/tree/main/skills/paper-figure-match 安装 paper-figure-match。
```

也可以[下载技能安装包](https://github.com/xingchuan0/paper-figure-match/releases/latest/download/paper-figure-match.zip)，解压后把 `paper-figure-match` 文件夹复制到一处技能目录。确认该文件夹里直接包含 `SKILL.md`，避免多套一层同名目录。

| 使用范围 | 最终文件路径 |
| --- | --- |
| macOS 或 Linux 当前用户 | `~/.agents/skills/paper-figure-match/SKILL.md` |
| Windows 当前用户 | `%USERPROFILE%\.agents\skills\paper-figure-match\SKILL.md` |
| 仅当前项目 | `<项目根目录>/.agents/skills/paper-figure-match/SKILL.md` |

同一个技能装一份即可。新开一个 Codex 对话，输入 `$paper-figure-match`。如果没有出现，重启 Codex 后再试。安装位置和发现方式可查阅 [OpenAI 技能指南](https://developers.openai.com/codex/skills/)。

## 第一次使用

提供两类材料。参考论文或截图决定图怎么画，自己的方法说明、代码、数据或现有草图决定图里画什么。如果知道图号，可以同时给出 PDF 页码，便于定位。

```text
$paper-figure-match 参考 reference.pdf 第 4 页的图 2，按 methods.md
里的真实流程画一张可编辑的 PPTX 框架图，论文通栏宽度为 178 mm。
左边放论文原图，右边放我的草稿，等宽比较。你先看对照图，找出差异并修改，
再把最终对照图直接展示出来。另存不含参考图的 PPTX 和矢量 PDF。
```

想先试一次，可以[下载包含示例的完整仓库](https://github.com/xingchuan0/paper-figure-match/archive/refs/heads/main.zip)，解压后在仓库根目录打开 Codex，使用[自带示例](examples/task.md)。

```text
$paper-figure-match 以 examples/reference.pdf 为视觉参考，按
examples/task.md 里的方法重新绘制 examples/draft.pdf。保留原文件，
另存可编辑的成图。把参考图、初稿和修订稿放在同一张对照图里给我看。
```

## 继续修改时怎么说

| 想调整的内容 | 可以直接复制的提示词 |
| --- | --- |
| 画面总觉得不像 | “原图固定在左边。找出布局和图标密度方面最明显的两处差别，改完再给我看并排效果。” |
| 字体还不对 | “固定内容、颜色和几何位置。试两套标签字体，SQL 用等宽字体。三列依次放论文原图、A 版、B 版。” |
| 合成多分图 | “保留 (a)–(d) 四个独立分组。给曲线和地图多留空间。按图的用途匹配参考图，并保留原文图号。” |
| 只评审不重画 | “把这两张图排成等宽对照，指出遗漏、数据变化和风格差异。不要修改原文件。” |

一般会得到可独立用于论文的成稿，以及含原图的对照稿。可用格式取决于当前环境中的绘图工具。需要在 PowerPoint 里继续改图时，请明确要求文字、箭头和模块使用原生可编辑对象。想在对照稿中直接修改，也可以要求把右侧画成可编辑分组。

## 单独运行对照工具

技能附带的 [Python 工具](skills/paper-figure-match/scripts/compare.py) 把已渲染的文件排成对照图。绘图和评审由 Codex 完成。日常在对话里调用技能时，可以把这些操作交给 Codex。

在仓库根目录中，如果已安装 [uv](https://docs.astral.sh/uv/)，可以运行

```sh
uv run skills/paper-figure-match/scripts/compare.py --plan examples/plan.json --width 800 -o outputs/review.png
```

也可以在 Python 3.10 以上的虚拟环境里执行

```sh
python -m pip install "Pillow>=10.4" "pypdfium2>=4.30"
python skills/paper-figure-match/scripts/compare.py examples/reference.pdf examples/draft.pdf examples/revised.pdf --labels 参考图 初稿 修订稿 -o outputs/review.pdf
```

- 用 `--grid --page 4` 给 PDF 第 4 页加定位网格，再用 `--crop` 从未标记的原页取图。图号和 PDF 页码可能不同。
- 多个分图可以用 [JSON 清单](examples/plan.json) 指定各自的页码和区域。PNG 按行拼成长图，PDF 每行一页。对照 PDF 为位图预览，投稿请从可编辑源文件另行导出。
- 如需中文列名，系统里要有中文字体，也可以用 `--font` 指定本机字体文件。PPTX 和 SVG 要先导出成 PDF 或 PNG。详见[中文命令示例](skills/paper-figure-match/references/zh-CN.md)。

## 使用边界和验证

- 画面相似不能证明研究方法正确。保留自己的数据、模块和箭头含义，避免把参考论文中的方法画进自己的研究流程。
- 脚本在本地读取文件。第一次安装依赖时可能需要联网。技能不会代你公开论文和对照稿。对外分享前，请确认原图是否适合再分发并保留来源。
- 在安装上述依赖后，运行 `python -m unittest discover -s tests -v` 可执行[测试](tests/)。如需重建示例 PDF，运行 `uv run examples/draw.py`。

[技能入口](skills/paper-figure-match/SKILL.md) · [中文操作指南](skills/paper-figure-match/references/zh-CN.md) · [MIT 许可证](LICENSE)
