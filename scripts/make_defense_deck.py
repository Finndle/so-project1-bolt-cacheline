#!/usr/bin/env python3
"""Build the F project defense deck (editable PowerPoint)."""
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

OUT = Path("deliverables/BOLT-cacheline-defense.pptx")
OUT.parent.mkdir(parents=True, exist_ok=True)

BG = RGBColor(0x0F, 0x17, 0x2A)
PANEL = RGBColor(0x1E, 0x29, 0x3B)
WHITE = RGBColor(0xF8, 0xFA, 0xFC)
MUTED = RGBColor(0x94, 0xA3, 0xB8)
TEAL = RGBColor(0x2D, 0xD4, 0xBF)
ORANGE = RGBColor(0xF5, 0x9E, 0x0B)
RED = RGBColor(0xF8, 0x71, 0x71)
FONT = "Microsoft YaHei"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def set_bg(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG


def text(slide, x, y, w, h, value, size=20, color=WHITE, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = value
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def bullets(slide, x, y, w, h, items, size=18, color=WHITE):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(10)
        run = p.add_run()
        run.text = "•  " + item
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.color.rgb = color
    return box


def card(slide, x, y, w, h, fill=PANEL):
    shape = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = fill
    return shape


def header(slide, kicker, title, number):
    set_bg(slide)
    text(slide, 0.7, 0.35, 10, 0.35, kicker.upper(), 11, TEAL, True)
    text(slide, 0.7, 0.7, 11.5, 0.8, title, 32, WHITE, True)
    text(slide, 12.35, 0.35, 0.5, 0.3, f"{number:02d}", 11, MUTED, False,
         PP_ALIGN.RIGHT)


def footer(slide, number):
    text(slide, 0.7, 7.12, 6, 0.25, "BOLT writable-data cache-line alignment",
         9, MUTED)
    text(slide, 12.3, 7.12, 0.4, 0.25, f"{number:02d}", 9, MUTED, False,
         PP_ALIGN.RIGHT)


def new_slide(kicker, title, number):
    slide = prs.slides.add_slide(BLANK)
    header(slide, kicker, title, number)
    footer(slide, number)
    return slide


# 1. Title
slide = prs.slides.add_slide(BLANK)
set_bg(slide)
text(slide, 0.8, 0.9, 3.0, 0.35, "LLVM BOLT · COURSE PROJECT", 11, TEAL, True)
text(slide, 0.8, 1.5, 11.7, 1.7,
     "Cache-line-aligned Writable Data Layout", 40, WHITE, True)
text(slide, 0.8, 3.35, 11.2, 0.6,
     "从代码引用热度到 false-sharing 消除", 22, MUTED)
line = slide.shapes.add_shape(1, Inches(0.8), Inches(3.95), Inches(1.8), Inches(0.06))
line.fill.solid(); line.fill.fore_color.rgb = ORANGE; line.line.color.rgb = ORANGE
text(slide, 0.8, 4.35, 6.0, 1.2,
     "BOLT 2/4/8 线程：3.2% – 23.3%\nDocker clean-room 可复现", 18, WHITE)
text(slide, 0.8, 6.45, 11.5, 0.3,
     "LLVM 24.0.0git  ·  BOLT 5bd538799a5d  ·  2026-12", 10, MUTED)

# 2. Problem
s = new_slide("01 · PROBLEM", "False sharing 让“独立变量”仍然互相拖慢", 2)
card(s, 0.7, 1.65, 5.9, 2.2)
text(s, 1.0, 1.9, 5.3, 0.4, "A 和 B 逻辑独立", 18, TEAL, True)
bullets(s, 1.0, 2.35, 5.2, 1.3,
        ["两个线程分别更新 A、B", "但 A、B 落在同一 cache line", "每次写都会 invalidate 对方的 cache line"], 14)
card(s, 6.8, 1.65, 5.8, 2.2)
text(s, 7.1, 1.9, 5.2, 0.4, "BOLT 现有 ReorderData", 18, ORANGE, True)
bullets(s, 7.1, 2.35, 5.2, 1.4,
        ["依赖 memory profile 的 data hotness", "普通 instrumentation profile 只有分支/调用", "没有 cache-line 对齐策略"], 14)
text(s, 0.7, 4.25, 11.9, 1.7,
     "结果：data reorder 统计为 0/0 events，\n热 writable data 仍可能共享同一 cache line。",
     24, WHITE, True)
text(s, 0.7, 6.0, 11.9, 0.5,
     "目标：从代码引用推导 hotness，并让 hot writable globals 按 64B 分开。",
     12, MUTED)

# 3. Idea
s = new_slide("02 · IDEA", "两个互补的改动", 3)
for i, (t, body, color) in enumerate([
    ("代码引用热度", "扫描热函数指令里的 data symbol\n按基本块执行次数累加", TEAL),
    ("64B cache-line 对齐", "writable section 的 hot symbol\n按 64 字节对齐", ORANGE),
]):
    x = 0.7 + i * 6.2
    card(s, x, 1.7, 5.8, 3.0)
    text(s, x + 0.35, 2.0, 5.1, 0.5, t, 22, color, True)
    text(s, x + 0.35, 2.7, 5.1, 1.5, body, 16, WHITE)
text(s, 0.7, 5.2, 11.9, 0.9,
     "默认关闭：不满足条件时保持原布局；\n容量不足时回退，不 abort。", 18, WHITE)

# 4. Pipeline
s = new_slide("03 · IMPLEMENTATION", "Pass 内部流程", 4)
steps = [
    ("Profile", "热函数\n基本块计数"),
    ("Code refs", "data symbol\nhotness"),
    ("Reorder", "排序 hot data\n生成新布局"),
    ("Align", "64B 对齐\n+ 容量保护"),
]
for i, (t, body) in enumerate(steps):
    x = 0.75 + i * 3.05
    card(s, x, 1.85, 2.55, 2.0)
    text(s, x + 0.2, 2.05, 2.1, 0.35, t, 16, TEAL, True)
    text(s, x + 0.2, 2.55, 2.1, 0.9, body, 13, WHITE)
    if i < 3:
        text(s, x + 2.65, 2.6, 0.3, 0.4, "→", 24, MUTED, True)
text(s, 0.7, 4.3, 11.9, 0.4, "关键文件", 11, MUTED, True)
bullets(s, 0.7, 4.75, 11.9, 1.5, [
    "bolt/lib/Passes/ReorderData.cpp：assignCodeRefData + setSectionOrder",
    "bolt/test/reorder-data-cache-line-align.c：lit 测试",
    "patch/0001-BOLT-data-align-prototype.patch：可应用到固定 BOLT commit",
], 13)

# 5. Options
s = new_slide("04 · INTERFACE", "选项与安全边界", 5)
card(s, 0.7, 1.6, 7.2, 4.8, RGBColor(0x11, 0x1B, 0x2E))
code = ["--reorder-data-code-refs", "--reorder-data-cache-line-align",
        "--reorder-data-cache-line-size=64"]
for i, c in enumerate(code):
    text(s, 1.0, 1.9 + i * 0.55, 6.6, 0.4, c, 16, TEAL if i < 2 else ORANGE)
card(s, 8.1, 1.6, 4.5, 2.2, RGBColor(0x11, 0x1B, 0x2E))
text(s, 8.4, 1.85, 3.9, 0.3, "调用示例", 11, MUTED, True)
text(s, 8.4, 2.3, 3.9, 1.3,
     "llvm-bolt app \\\n  -data=prof.fdata \\\n  -reorder-data=.data \\\n  -reorder-data-code-refs \\\n  -reorder-data-cache-line-align", 10, WHITE)
text(s, 0.7, 4.0, 11.9, 0.35, "安全约束", 12, MUTED, True)
bullets(s, 0.7, 4.4, 11.9, 1.9, [
    "选项默认 false；只有显式开启才进入对齐逻辑",
    "只对 writable section 的 hot data 生效",
    "对齐后超出 section 大小时回退原 alignment",
    "不修改代码语义，只改数据布局",
], 15)

# 6. Setup
s = new_slide("05 · METHOD", "实验设置：只差一个对齐选项", 6)
card(s, 0.7, 1.65, 5.7, 4.2)
text(s, 1.0, 1.9, 5.1, 0.35, "负载", 15, TEAL, True)
bullets(s, 1.0, 2.35, 5.0, 3.0, [
    "2/4/8 个 volatile globals",
    "对应数量的线程，pin 到不同 CPU",
    "每线程固定迭代次数",
    ".data 末尾留 padding 提供 section slack",
], 14)
card(s, 6.7, 1.65, 5.9, 4.2)
text(s, 7.0, 1.9, 5.2, 0.35, "对比", 15, ORANGE, True)
bullets(s, 7.0, 2.35, 5.2, 3.0, [
    "reorder：code-refs，不对齐",
    "align：再加 cache-line-align",
    "同一 profile、同一 BOLT pipeline",
    "指标：CLOCK_MONOTONIC wall time",
], 14)

# 7. 2-thread results
s = new_slide("06 · RESULTS", "2 线程：4.0%，CI 下界 2.93%", 7)
card(s, 0.7, 1.6, 4.3, 3.7)
text(s, 1.0, 1.85, 3.7, 0.4, "中位数", 12, MUTED, True)
text(s, 1.0, 2.3, 3.6, 0.7, "4.00%", 40, TEAL, True)
text(s, 1.0, 3.1, 3.7, 0.4, "95% CI 2.93% – 5.17%", 12, WHITE)
text(s, 1.0, 3.8, 3.7, 0.8, "reorder 0.0900s\nalign   0.0863s", 13, MUTED)
card(s, 5.3, 1.6, 7.3, 3.7)
rows = [("版本", "中位数", "均值"),
        ("reorder", "0.0900s", "0.0903s"),
        ("align", "0.0863s", "0.0864s")]
tbl = s.shapes.add_table(len(rows), 3, Inches(5.6), Inches(1.95), Inches(6.6),
                         Inches(2.2)).table
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        cell.fill.solid()
        cell.fill.fore_color.rgb = PANEL if r else RGBColor(0x11, 0x1B, 0x2E)
        for p in cell.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER
            for run in p.runs:
                run.font.name = FONT
                run.font.size = Pt(12)
                run.font.bold = r == 0
                run.font.color.rgb = TEAL if r == 0 else WHITE
text(s, 0.7, 5.6, 11.9, 0.8,
     "同一 BOLT pipeline，只差 -reorder-data-cache-line-align；仍 >2%。", 15, WHITE)

# 8. Scaling chart
s = new_slide("07 · SCALING", "争用越强，收益越大", 8)
data = CategoryChartData()
data.categories = ["2 线程", "4 线程", "8 线程"]
data.add_series("中位数提升 %", (4.0, 6.44, 20.07))
chart = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.7),
                           Inches(1.6), Inches(7.4), Inches(4.9), data).chart
chart.has_legend = False
chart.has_title = False
plot = chart.plots[0]
plot.has_data_labels = True
plot.data_labels.font.size = Pt(14)
plot.data_labels.font.color.rgb = WHITE
plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
plot.gap_width = 70
for i, color in enumerate((TEAL, TEAL, ORANGE)):
    pt = plot.series[0].points[i]
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = color
chart.font.name = FONT
chart.font.color.rgb = WHITE
chart.value_axis.has_major_gridlines = False
chart.value_axis.minimum_scale = 0
chart.value_axis.maximum_scale = 24
chart.value_axis.major_unit = 4
chart.value_axis.tick_labels.font.size = Pt(11)
chart.category_axis.tick_labels.font.size = Pt(13)
card(s, 8.4, 1.7, 4.2, 4.6)
text(s, 8.7, 1.95, 3.6, 0.4, "解释", 15, TEAL, True)
text(s, 8.7, 2.45, 3.6, 3.4,
     "同一 cache line 上的写竞争\n随线程数增加而放大。\n\n"
     "8 线程两轮：\n20.07% / 23.33%", 15, WHITE)

# 9. Cache line size
s = new_slide("08 · SENSITIVITY", "64B 是稳健默认值", 9)
rows = [("对齐", "提升"), ("64B", "3.42%"), ("128B", "3.89%"), ("256B", "3.68%")]
tbl = s.shapes.add_table(len(rows), 2, Inches(0.9), Inches(1.8), Inches(5.8),
                         Inches(3.0)).table
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        cell.fill.solid()
        cell.fill.fore_color.rgb = PANEL if r else RGBColor(0x11, 0x1B, 0x2E)
        for p in cell.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER
            for run in p.runs:
                run.font.name = FONT
                run.font.size = Pt(16)
                run.font.bold = r == 0
                run.font.color.rgb = ORANGE if r == 0 else WHITE
text(s, 7.0, 1.9, 5.5, 0.4, "结论", 15, TEAL, True)
bullets(s, 7.0, 2.4, 5.4, 2.7, [
    "三种对齐都超过 2%",
    "64B 是 x86 标准 cache line",
    "128/256 没有显著额外收益",
    "更大对齐会增加数据膨胀",
], 15)
text(s, 0.9, 5.3, 11.8, 0.5, "20 次/组，2 线程负载。", 11, MUTED)

# 10. Docker
s = new_slide("09 · REPRODUCIBILITY", "Docker：从干净 clone 也能复现", 10)
items = [("direct", "4.55%"), ("clean-room", "4.22%"),
         ("GitHub remote", "4.05%"), ("hardening", "3.78%–5.00%")]
for i, (label, val) in enumerate(items):
    x = 0.7 + i * 3.05
    card(s, x, 1.75, 2.7, 2.2)
    text(s, x + 0.2, 2.0, 2.3, 0.35, label, 11, MUTED, True)
    text(s, x + 0.2, 2.5, 2.3, 0.7, val, 24, TEAL, True)
text(s, 0.7, 4.4, 11.9, 1.6,
     "docker build -f docker/Dockerfile -t bolt-data-align .\n"
     "docker run --rm bolt-data-align", 15, WHITE)
text(s, 0.7, 6.1, 11.9, 0.3, "镜像内含 patched llvm-bolt、runtime libs、负载与 A/B 脚本。",
     11, MUTED)

# 11. Why
s = new_slide("10 · MECHANISM", "为什么 reorder 单独没有用", 11)
card(s, 0.7, 1.65, 5.8, 3.8)
text(s, 1.0, 1.9, 5.2, 0.4, "只 reorder", 18, RED, True)
text(s, 1.0, 2.5, 5.1, 2.4,
     "a = 0x801000\nb = 0x801010\n\n仍在同一 cache line\n→ 约 -0.3%，无收益", 16, WHITE)
card(s, 6.8, 1.65, 5.8, 3.8)
text(s, 7.1, 1.9, 5.2, 0.4, "reorder + align", 18, TEAL, True)
text(s, 7.1, 2.5, 5.1, 2.4,
     "a = 0x801000\nb = 0x801040\n\n64B 分开\n→ 2.75% – 23.33%", 16, WHITE)
text(s, 0.7, 5.9, 11.9, 0.5, "对齐必须依赖 code-refs hotness；没有热度时布局完全不变。",
     14, MUTED)

# 12. Limitations
s = new_slide("11 · LIMITATIONS", "边界与限制", 12)
bullets(s, 0.9, 1.7, 5.8, 4.5, [
    "只支持 .data；.bss 触发 BOLT fixup 限制",
    "依赖原 section 有足够 slack",
    "SQLite 因 PIC jump table 未启用 data reorder",
], 15)
bullets(s, 7.0, 1.7, 5.6, 4.5, [
    "未验证真实多线程服务",
    "无 PMU，不能报告硬 cache miss",
    "微基准结果不能直接外推到生产",
], 15)
text(s, 0.9, 6.1, 11.8, 0.4, "这些限制已在设计文档和答辩提纲中明确写出。",
     11, MUTED)

# 13. Conclusion
s = new_slide("12 · CONCLUSION", "结论", 13)
text(s, 0.9, 1.8, 11.5, 1.2,
     "一个可选的 BOLT data-layout 优化：\n代码引用热度 + 64B cache-line 对齐",
     28, WHITE, True)
bullets(s, 0.9, 3.4, 11.5, 2.4, [
    "2/4/8 线程均有正收益，争用越强收益越大",
    "Docker clean-room 与 GitHub 远端 clone 均可复现",
    "选项默认关闭，容量不足回退，不改变语义",
], 17)
text(s, 0.9, 6.2, 11.5, 0.4, "谢谢 · Q & A", 14, TEAL, True)

notes = [
    "开场：F 选题，目标是在 BOLT 上做一个可选的 data-layout 优化。",
    "问题：A/B 逻辑独立但共享 cache line；BOLT 原有 ReorderData 依赖 memory profile，普通 instrumentation 没有 data hotness。",
    "核心思路：code-refs 热度 + 64B 对齐，二者互补，缺一不可。",
    "实现路径：profile -> code refs -> reorder -> align；关键在 ReorderData.cpp。",
    "接口：三个选项，默认关闭；容量不足回退，避免扩容崩溃。",
    "实验方法：2/4/8 线程，同一 profile、同一 pipeline，只差 align 选项。",
    "2 线程主结果：中位数 4.0%，CI 2.93–5.17；reorder 单独无收益。",
    "线程扩展：2/4/8 线程收益 4.0/6.44/20.07%，争用越强收益越大。",
    "cache-line 大小：64/128/256 都超过 3%，64B 是标准默认值。",
    "Docker：direct/clean-room/远端 clone/hardening 都复现，最低 3.78%。",
    "机制：只 reorder 时 a/b 仍在同一行；align 后 64B 分开，才消除 false sharing。",
    "限制：.bss、section slack、SQLite PIC jump table、真实服务、无 PMU；答辩时如实说明。",
    "结论：2/4/8 线程正收益，Docker 可复现，选项安全默认关闭。",
]
for slide, note in zip(prs.slides, notes):
    slide.notes_slide.notes_text_frame.text = note

prs.save(OUT)
print(f"saved {OUT} slides={len(prs.slides)}")
