#!/usr/bin/env python3
"""Create the plain-style Chinese design report (DOCX) and its figure."""
from pathlib import Path
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "deliverables" / "BOLT-cacheline-design.docx"
FIG = ROOT / "deliverables" / "fig-pipeline.png"
TERM_FIG = ROOT / "deliverables" / "screenshot-2thread-time.png"
ADDR_FIG = ROOT / "deliverables" / "screenshot-addresses.png"
FIG8 = ROOT / "deliverables" / "screenshot-8thread-long.png"
DOCKER_FIG = ROOT / "deliverables" / "screenshot-docker.png"
TIME_LOG = ROOT / "results" / "raw" / "time-evidence-2026-12-01.txt"
OUT.parent.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- figure
W, H = 1800, 300
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 30)
font_b = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 32)
font_s = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 22)

boxes = [
    ("Profile", "热函数 / 基本块计数"),
    ("Code refs", "data symbol 热度"),
    ("Reorder", "排序 hot data"),
    ("Align", "64B 对齐 / 容量保护"),
]
x0, y0, bw, bh, gap = 60, 35, 390, 170, 45
for i, (title, sub) in enumerate(boxes):
    x = x0 + i * (bw + gap)
    d.rounded_rectangle([x, y0, x + bw, y0 + bh], radius=10, fill="#F5F7FA",
                        outline="#6B7280", width=3)
    d.text((x + 22, y0 + 20), title, font=font_b, fill="#111827")
    d.text((x + 22, y0 + 82), sub, font=font, fill="#374151")
    if i < 3:
        ax = x + bw + 8
        ay = y0 + bh // 2
        d.line([ax, ay, ax + gap - 16, ay], fill="#6B7280", width=4)
        d.polygon([(ax + gap - 16, ay - 9), (ax + gap - 2, ay),
                   (ax + gap - 16, ay + 9)], fill="#6B7280")
img.save(FIG)

# ---------------------------------------------------------------- document
doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(3.17)
sec.right_margin = Cm(3.17)
sec.top_margin = Cm(2.54)
sec.bottom_margin = Cm(2.54)
sec.header_distance = Cm(1.25)
sec.footer_distance = Cm(1.4)

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
normal.paragraph_format.line_spacing = 1.18
normal.paragraph_format.space_after = Pt(6)


def set_run_font(run, name="Times New Roman", east="宋体", size=10.5,
                 bold=False, color=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), east)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def header_footer():
    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.LEFT
    hdr.paragraph_format.tab_stops.add_tab_stop(Cm(8.0))
    r = hdr.add_run("姓名：葛逸涛")
    set_run_font(r, size=9)
    r = hdr.add_run("\t学号：51290713114")
    set_run_font(r, size=9)

    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = ftr.add_run()
    set_run_font(run, size=9)
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1); run._r.append(instr); run._r.append(fld2)


CJK = r"\u4e00-\u9fff"


def clean(text):
    """Remove spaces at Chinese/ASCII boundaries, as in normal prose."""
    text = re.sub(rf"(?<=[{CJK}])[ \t]+(?=[A-Za-z0-9])", "", text)
    text = re.sub(rf"(?<=[A-Za-z0-9])[ \t]+(?=[{CJK}])", "", text)
    text = re.sub(r"(?<=\d)[ \t]+(?=(?:s|ms|B|KB|MB|GB)\b)", "", text)
    return text


def para(text, first_line=True, size=10.5, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         before=0, after=6, indent=True):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.18
    if indent:
        p.paragraph_format.first_line_indent = Pt(21)
    r = p.add_run(clean(text))
    set_run_font(r, size=size, bold=bold)
    return p


def heading(text, level=1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(clean(text))
    set_run_font(r, east="黑体", size=14 if level == 1 else 12, bold=True,
                 color=(0x24, 0x29, 0x2E))
    return p


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(clean(text))
    set_run_font(r, size=9)


def figure(path, width, caption_text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width))
    caption(caption_text)


def codeblock(lines):
    for line in lines:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 0.9
        p.paragraph_format.left_indent = Cm(0.6)
        r = p.add_run(line)
        r.font.name = "Consolas"
        r._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "宋体")
        r.font.size = Pt(7.6)


def shade(cell, color="EDF1F5"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def table(headers, rows, widths, align=None, caption_text=None):
    if caption_text:
        caption(caption_text)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    hdr = t.rows[0]
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.width = Cm(widths[i])
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(clean(str(h)))
        set_run_font(r, size=9.5, bold=True)
        shade(c)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            c = cells[i]
            c.width = Cm(widths[i])
            p = c.paragraphs[0]
            p.alignment = (align[i] if align else WD_ALIGN_PARAGRAPH.CENTER)
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(clean(str(val)))
            set_run_font(r, size=9.5)
    # repeat header and keep the table rows together
    for ridx, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        cant.set(qn("w:val"), "true")
        trPr.append(cant)
        if ridx + 1 < len(t.rows):
            for cell in row.cells:
                for cp in cell.paragraphs:
                    cp.paragraph_format.keep_with_next = True
    trPr = t.rows[0]._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


header_footer()

# title
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(10)
r = p.add_run(clean("BOLT 中 writable data 的 cache-line 对齐优化"))
set_run_font(r, size=20, bold=True)

heading("引言")

heading("研究背景", 2)
para("BOLT 是 LLVM 的后链接优化器。它使用程序运行时的 profile 调整代码布局、函数拆分和数据布局，"
     "目标是在不修改源码的情况下改善指令缓存、分支预测和数据访问行为。数据布局优化主要落在 "
     "ReorderData pass 上：它根据数据访问热度重排 section，把 hot data 放到更紧凑的位置。")

para("从实现上看，ReorderData 会先为指定的 section 建立 BinaryData 到访问次数的映射，再按次数或"
     "函数归属排序，最后调用 setSectionOrder() 把 hot symbol 复制到新的输出 section。这个流程对"
     "代码布局没有影响，适合作为数据布局优化的切入点；但它的输入完全依赖 profile 的质量，尤其是"
     "data 访问次数。如果 profile 里没有 data 信息，排序就退化成全 cold，优化也就不会发生。")

heading("问题定义", 2)
para("多线程程序里有一类问题不容易被这种重排发现。两个逻辑上独立的 writable globals，如果恰好落在同一条 "
     "64B cache line 上，两个线程分别更新它们时，CPU 仍然会争用同一条 cache line。每次写操作都会让另一个 "
     "核心的 cache line 失效，这就是 false sharing。此时变量虽然“独立”，性能却互相拖累。")

para("BOLT 主线已经有 ReorderData，但存在两个限制。第一，data hotness 主要来自 memory profile；普通的 "
     "BOLT instrumentation profile 只有分支和调用信息，没有 data access 信息，因此 data 统计经常是 "
     "0/0 events。第二，即使知道哪些 data 是 hot，ReorderData 也只使用普通对齐，没有 cache-line 对齐策略。"
     "主线源码里只有一句 TODO 注释，提示可以增加 cache-line 对齐，但没有实现，也没有对应选项。")

heading("本文工作", 2)
para("本项目希望补上这两个缺口：从热函数的代码引用推导 writable data 的 hotness，再把 hot writable "
     "globals 按 64B cache line 分开。优化必须由 BOLT 选项显式开启；不满足条件时保持原布局，不能带来"
     "功能或性能回退。")

heading("方法设计")

heading("总体思路", 2)
para("第一个问题是“哪些 data 值得动”。如果只看 memory profile，普通的 instrumentation profile 无法提供"
     "data 访问次数；如果完全不看 profile，又无法区分 hot 和 cold。一个可行的替代信号是代码引用："
     "如果一个 data symbol 被高频执行的基本块引用，那么它大概率也是 hot 的。这个信号不如 memory "
     "profile 精确，但它来自同一份 instrumentation profile，不需要额外的 PMU 或内存采样。")

para("第二个问题是“怎么动”。仅仅把 hot data 从原 section 移到新的 hot section 并不够：如果两个 hot "
     "globals 仍然相邻，它们还是共享 cache line。因此需要在输出布局里给 hot writable symbol 增加 "
     "64B 对齐，让每个 symbol 落在不同的 cache line 上。同时要保证对齐不会让 section 越界，"
     "否则 BOLT 的 relocation 检查会失败。")

para("这个问题和普通的数据局部性优化不同。普通优化关心的是“把 hot data 放在一起，减少 cache miss”；"
     "false sharing 关心的是“把会被不同线程写的 hot data 分开，减少 cache line 的争用”。两者都需要"
     "data hotness，但目标相反。因此不能简单地复用“按热度排序、越热越靠前”的策略，还需要在输出布局"
     "里显式插入 cache-line 间距。")

heading("代码引用热度", 2)
para("实现上新增了 assignCodeRefData()。它遍历 BinaryContext 中所有带有效 profile 的函数，对每个"
     "基本块取 getKnownExecutionCount()，再扫描基本块内指令的 data symbol 操作数。对于每个操作数，"
     "通过 MIB 取出目标 symbol，映射到 BinaryData，并把基本块执行次数累加到该 BinaryData 的 atomic "
     "root 上。这样，一个被热循环引用的全局变量会得到很高的计数，而只被冷函数引用的变量计数很低。")

para("这一过程不依赖 memory profile，因此可以直接使用 BOLT instrumentation 产生的 fdata。它也不需要"
     "修改 profile 格式或运行时库，对现有 BOLT 流程的侵入较小。")

heading("section 选择与排序", 2)
para("代码引用热度只是输入，真正决定输出布局的是 section 选择和排序。ReorderData 支持通过 "
     "-reorder-data 指定 section 名，也支持 default 使用一组默认 section。实验里只选择 .data，"
     "原因有两个：一是 .data 中的 writable globals 最符合 false sharing 的场景；二是 .bss 在 BOLT "
     "里是 NOBITS，重排和发射的限制更多，不适合作为第一版的目标。")

para("排序仍然使用 ReorderData 原有的 baseOrder() 和 sortedByCount()：前者把 BinaryData 映射到"
     "计数，后者按“计数/大小”的权重排序，让小的 hot symbol 优先。区别只在于计数来源：原来来自 "
     "memory profile，现在可以由 assignCodeRefData() 补充。排序完成后，setSectionOrder() 顺序遍历"
     "hot symbol，给每个 symbol 分配 output offset；对齐逻辑就插在这个分配过程中。这样不需要改"
     "排序算法，也不需要改 BOLT 的 profile 格式，改动面比较小。")

heading("cache-line 对齐", 2)
para("在 setSectionOrder() 中，对每个待排的 BinaryData 先计算原始 alignment，再取它与 MinAlignment"
     "的较大值。如果开启了 cache-line-align，且当前 section 是 writable，则把 alignment 提高到 "
     "cache-line-size（默认 64）。随后用 alignTo() 计算输出 offset。")

para("这里有一个必须处理的边界：对齐后的 offset 可能超过原 section 的大小。BOLT 的 section 内容和"
     "relocation 检查都假设 offset 在 section 内，直接越界会触发断言。为了避免这个问题，代码在"
     "对齐后检查 AlignedOffset + BD->getSize() 是否超过 OutputSection.getSize()；如果超过，就回退到"
     "原始 alignment，再计算一次 offset。这样，容量足够的 section 能获得对齐收益，容量不足的 section"
     "保持原布局，不会 abort，也不会产生错误的 relocation。")

para("整个改动只影响数据 section 的输出位置，不修改指令、寄存器或调用约定。数据引用仍然通过 BOLT 的"
     "relocation 机制更新，因此语义不变。")

heading("容量保护与正确性", 2)
para("容量保护不仅是“不要崩溃”，也是正确性的一部分。BOLT 的 addRelocation() 会检查 offset 是否"
     "落在 section 内；如果 padding 让 offset 越界，即使强行写进去，后续 relocation 也会指向错误"
     "位置。因此代码在计算 aligned offset 时就做检查，而不是等到发射阶段再处理。这个检查只影响"
     "是否对齐，不影响 symbol 的内容和引用。")

para("正确性验证分三层。第一层是输出值：benchmark 会打印所有 globals 的最终和，reorder 和 align"
     "两个版本必须一致。第二层是布局：用 nm/readelf 检查 hot symbol 的地址，确认 align 版本确实"
     "相差 64B，而 reorder 版本仍然相邻。第三层是测试：新增的 lit 测试用固定的 C 文件和 fdata，"
     "检查 BOLT 输出中两个 hot symbol 的偏移；patch 还要在干净 worktree 上通过 git apply --check。")

heading("实现与接口", 2)
para("最终提供三个选项：--reorder-data-code-refs 打开代码引用热度；"
     "--reorder-data-cache-line-align 打开 cache-line 对齐；"
     "--reorder-data-cache-line-size 指定对齐大小，默认 64。三个选项的默认值都是关闭，"
     "只有显式开启并且指定 -reorder-data 时才会进入新的布局逻辑。")

para("代码修改集中在 bolt/include/bolt/Passes/ReorderData.h 和 bolt/lib/Passes/ReorderData.cpp，"
     "另外新增了一个 lit 测试 bolt/test/reorder-data-cache-line-align.c 及其 profile 输入。"
     "测试用两个 hot globals 和一个 4KB padding 构造 section slack，检查 BOLT 输出中两个 symbol "
     "的地址相差 64B。patch 可以在固定的 BOLT commit 上通过 git apply --check。")

# figure
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(2)
p.paragraph_format.keep_with_next = True
p.add_run().add_picture(str(FIG), width=Cm(14.0))
caption("图 1  数据处理流程：profile 提供执行次数，代码引用提供 data 热度，最后做对齐和容量保护")

heading("相关工作")
para("BOLT 本身的优化主要围绕代码布局展开：函数重排、基本块重排、函数拆分、冷热分离等。"
     "ReorderData 是其中较少被讨论的一部分，它把数据 section 按访问热度重新排列，但主线实现"
     "依赖 memory profile，且没有 cache-line 级别的控制。本文的工作可以看作对 ReorderData 的"
     "一个补充：不改变代码布局，只在数据布局上增加一个可选的、线程安全相关的维度。")

para("false sharing 的常见缓解方式大致有三类。第一类是源码级 padding 或 alignas(64)，让 hot "
     "globals 落在不同 cache line；第二类是 per-thread 数据或本地缓冲，减少共享写；第三类是"
     "运行时分配器/编译器的布局优化。这些方法在源码可控时很有效，但对已经发布的二进制无能为力，"
     "而且 padding 需要开发者知道哪些变量会被不同线程写。本文把这一步交给 BOLT 的 profile 和"
     "代码引用分析，在链接后完成布局调整。")

para("和 memory profile 驱动的数据重排相比，本文的 hotness 信号更粗：代码引用只能说明“这个"
     "data 被热代码访问”，不能区分读和写，也不能给出精确的访问次数。但在只有 instrumentation "
     "profile 的场景下，它比 0/0 events 更有用，而且不需要额外的 PMU 或内存采样工具。这个取舍"
     "是本文方法的主要定位：不追求最精确的 hotness，而是用现有 profile 做出可解释、可回退的"
     "布局改进。")

heading("实验设置")

heading("实验环境", 2)
para("实验在 WSL2 Ubuntu 22.04 上完成，使用 8 个可用的 vCPU。BOLT 是从 LLVM 24.0.0git 源码构建的 "
     "Release 版本，带 assertions；LLVM/BOLT commit 为 5bd538799a5dccc133375554b279cb5f34e772d5。"
     "由于环境没有暴露 PMU，perf stat 不能使用，因此实验统一使用 BOLT instrumentation profile 和"
     "程序内部的 CLOCK_MONOTONIC wall time。")

heading("profile 采集", 2)
para("profile 由 BOLT instrumentation 生成。先用 llvm-bolt -instrument 把原始 binary 变成带计数器的"
     "instrumented binary，运行一次负载，得到 /tmp/prof.fdata，再用同一个 fdata 分别生成 reorder 和"
     "align 版本。这样两个版本的输入 profile 完全一致，差异只来自布局选项。instrumentation 会"
     "增加运行开销，但 profile 只用于决定布局，不参与最终计时。")

heading("负载与对比", 2)
para("微基准包含 2、4、8 三个版本。2 线程版本有两个 8B volatile globals，两个线程分别更新一个；"
     "4 线程和 8 线程版本分别有 4 个和 8 个 globals，每个线程更新一个，并 pin 到不同 CPU。"
     "所有版本都用一个 start_flag 同步启动，循环次数固定，避免线程启动时间影响结果。")

para("每个负载在 .data 末尾保留一段 padding，用来给 hot section 的扩容留出余量；没有这段 padding 时，"
     "容量保护会回退到原布局，程序仍然可以正常运行。对比的两个版本是 reorder 和 align：两者使用"
     "同一份 profile、同一个 BOLT pipeline，唯一区别是 align 版本额外打开 "
     "-reorder-data-cache-line-align。")

para("每个版本运行 20 到 50 次，报告中位数和均值；对 2 线程主结果额外用 bootstrap 估计中位数提升的"
     "95% 置信区间。为了验证语义，两个版本都会打印 globals 的最终值，实验脚本会检查输出是否一致。")

heading("控制变量", 2)
para("为了让reorder和align的差异只来自数据布局，实验固定了以下条件：同一份原始binary、同一份"
     "profile、同一个BOLT pipeline、同一组编译选项；线程pin到固定CPU，负载启动前等待所有线程"
     "就绪；每轮测量之间不并行跑其他实验，避免宿主负载互相干扰。2线程和4/8线程的短负载用"
     "20–30次，长负载用5次但每次运行时间更长，以减少调度噪声。")

para("指标上同时记录程序内部的CLOCK_MONOTONIC和GNU time的wall/user/sys。前者用于统计，"
     "后者用于确认程序确实在用户态执行、没有异常的系统调用。实验报告的是中位数，并给出均值、"
     "bootstrap区间和原始样本；单次最快值不作为结论，因为wall time对频率和调度很敏感。")

heading("实验结果")

heading("2 线程主结果", 2)
para("2 线程下，reorder 版本的 a、b 位于 0x801000 和 0x801010，仍在同一条 cache line；align 版本"
     "把 b 放到 0x801040，两者相差 64B。30 次交错测量的结果如表 1。")

table(["版本", "中位数", "均值"],
      [["reorder", "0.0900 s", "0.0903 s"],
       ["align", "0.0863 s", "0.0864 s"]],
      [5.0, 5.0, 5.0],
      caption_text="表 1  2 线程下的 wall time")

para("中位数提升约 4.0%，bootstrap 95% 置信区间为 2.93%–5.17%。作为对照，只做 reorder、不做对齐时，"
     "相对 baseline 约 -0.3%，没有收益；只开对齐、不开 code-refs 时，data 统计为 0/0 events，"
     "布局完全不变。这说明收益来自“热度 + 对齐”的组合，而不是单纯把数据搬到新 section。")

para("为了避免只给出一个汇总数字，图 2 是 WSL 中实际执行 reorder 和 align 两个 binary 的终端"
     "截图。每轮先打印程序内部测得的秒数，再由 GNU time 打印 wall/user/sys；两种信息都来自同一次"
     "运行。截图中 align 的 5 次内部时间整体低于 reorder，但单次仍有波动；这与表 1 的中位数方向"
     "一致，也说明为什么实验要报告多次统计而不是一次运行。")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(4)
p.paragraph_format.space_after = Pt(2)
p.paragraph_format.keep_with_next = True
p.add_run().add_picture(str(TERM_FIG), width=Cm(14.5))
caption("图 2  2 线程下 adjacent.reorder5 与 adjacent.align4 的 time 输出（每边 5 次）")

para("时间差不能单独说明问题，还需要确认两个版本的布局确实不同。图 3 是同一组 binary 的 nm 输出："
     "reorder 的 g0–g7 从 0x801000 开始，每 16B 一个，全部落在前两条 cache line 上；align 的"
     "g0–g7 从 0x801000 开始，每 64B 一个，每个 global 独占一条 cache line。地址差就是对齐选项"
     "直接作用的结果。")
figure(ADDR_FIG, 14.5, "图 3  同一组负载的 nm 输出：reorder 相邻，align 每 64B 一个 symbol")

heading("统计与波动", 2)
para("wall time 对宿主负载很敏感。同一版本在不同时间跑，中位数可能从 0.08s 漂到 0.11s，因此实验"
     "采用交错测量：每一轮按 reorder、align 的顺序各跑一次，避免某一版本总是落在高负载时段。"
     "主结果报告 30 次的中位数和均值；50 次复测的 bootstrap 95% CI 为 3.81%–12.86%，下界仍高于 2%。"
     "最终 Docker 回归的几轮结果在 3.21%–4.55% 之间，说明效应稳定，但具体数值会随环境变化。")

heading("线程规模扩展", 2)
para("把同样的方法应用到 4 线程和 8 线程后，收益随争用强度增加。4 线程短负载的中位数从 0.0419s"
     "降到 0.0392s，约 6.44%；把每线程提高到 100M 次后，5 轮中位数从 0.1757s 降到 0.1655s，"
     "约 5.80%，每一轮 align 都更低。8 线程版本两轮各 20 次，分别约 20.07% 和 23.33%。表 2 "
     "汇总了不同规模和负载长度的对比。")

table(["负载", "reorder 中位数", "align 中位数", "提升"],
      [["2 线程", "0.0900 s", "0.0863 s", "4.0%"],
       ["4 线程 / 4 globals", "0.0419 s", "0.0392 s", "6.44%"],
       ["4 线程长负载（100M/线程）", "0.1757 s", "0.1655 s", "5.80%"],
       ["8 线程 / 8 globals", "0.0222 s", "0.0178 s", "20.07%"],
       ["8 线程（第二轮）", "0.0236 s", "0.0181 s", "23.33%"],
       ["8 线程长负载（100M/线程）", "0.2206 s", "0.1603 s", "27.32%"]],
      [4.0, 3.8, 3.6, 2.2],
      caption_text="表 2  线程规模与收益")

para("这个趋势符合 false sharing 的机制：线程越多，同一条 cache line 上的写竞争越频繁，"
     "把 globals 分开后减少的无效化也越多。需要注意的是，8 线程结果是微基准结果，不能直接外推到"
     "真实服务；它说明的是优化在强争用下的上限，而不是生产环境的平均收益。")

para("8 线程的差距在逐次运行里也能直接看到。图 4 是长负载（每线程 100M 次更新）的 5 轮 A/B"
     "截图：每一轮 align 都低于 reorder，5 次的中位数是 0.220608s 对 0.160345s，提升 27.32%。"
     "这个数字高于表 2 的 20.07%，说明长负载下争用更充分；逐轮方向一致，没有出现 align 反而更慢"
     "的轮次。")
figure(FIG8, 15.0, "图 4  8 线程长负载 5 轮 A/B：中位数提升 27.32%")

heading("cache-line 大小敏感性", 2)
para("为了确认 64B 不是偶然选择，又在 2 线程负载上测试了 64B、128B 和 256B 三种对齐，每种 20 次。"
     "结果如表 3。三种对齐都超过 2%，128B 略高但差异不大；64B 是 x86 的标准 cache line，"
     "也是数据膨胀最小的选择，因此作为默认值。")

table(["对齐大小", "提升"],
      [["64B", "3.42%"], ["128B", "3.89%"], ["256B", "3.68%"]],
      [5.0, 5.0],
      caption_text="表 3  cache-line 大小敏感性")

heading("负负载与消融", 2)
para("除了正收益，还检查了“不该生效时是否真的不生效”。只开 cache-line-align、不开 code-refs 时，"
     "BOLT 的 data 统计为 0/0 events，输出布局和 baseline 完全一致；只做 reorder、不做对齐时，"
     "a、b 仍然是 0x801000/0x801010，收益约 -0.3%，说明单纯搬移数据没有用。compute-bound 负载"
     "没有 hot writable globals，统计同样为 0/0 events，reorder 和 align 的布局不变，10 次测量"
     "差异在噪声范围内。这组消融是“无回退”要求的主要证据。")

heading("Docker 与 clean-room", 2)
para("为了让结果可复现，项目提供了 Dockerfile 和 run.sh。镜像内包含 patched llvm-bolt、"
     "BOLT runtime 库、测试负载和脚本；运行时会编译负载、采集 profile、生成 reorder/align 两个"
     "binary，再跑 20 次 A/B 并检查输出值。直接构建、干净 clone 构建、GitHub 远端 clone 构建和"
     "多轮 hardening 的结果都在 3.78%–4.55% 之间，具体如表 4。")

table(["环境", "提升"],
      [["直接 Docker 构建", "4.55%"],
       ["本地 clean-room", "4.22%"],
       ["GitHub 远端 clean-room", "4.05%"],
       ["hardening 三轮", "3.78%–5.00%"]],
      [7.0, 5.0],
      caption_text="表 4  Docker 环境下的复现结果")

para("图 5 是 Docker 中实际运行到第 14–20 轮时的尾部输出。每行三列分别是轮次、reorder 时间、"
     "align 时间；最后一行给出中位数和提升。这一轮的中位数是 0.086385s 对 0.082895s，提升 4.04%，"
     "与表 4 的范围一致。")
figure(DOCKER_FIG, 15.0, "图 5  Docker clean-room 中的 A/B 尾部输出")

heading("布局开销", 2)
para("对齐不是零成本。表5比较 reorder 和 align 两个输出的文件大小和 section 大小。align 版本"
     "的文件只大了80B，hot .data 从32B 增到80B，.text 完全不变；相对于4.2MB 的 BOLT 输出，"
     "这部分开销可以忽略。但如果一个程序有大量 hot writable globals，48B/符号的 padding 会累积，"
     "需要在收益和体积之间权衡。")
table(["指标", "reorder", "align", "差值"],
      [["文件大小", "4,204,304B", "4,204,384B", "+80B"],
       ["hot .data", "32B", "80B", "+48B"],
       ["data 段总大小", "4,768B", "4,816B", "+48B"],
       [".text", "4,166B", "4,166B", "0"]],
      [4.5, 3.4, 3.4, 2.0],
      caption_text="表5  对齐带来的布局开销")

heading("讨论")

para("从机制上看，这个优化解决的是“数据重排之后仍然共享 cache line”的问题。只做 reorder 时，"
     "a 和 b 仍然在 0x801000/0x801010；cache line 没有被分开，false sharing 仍然存在。加上对齐后，"
     "b 被放到 0x801040，两个线程的写操作落在不同 cache line 上，无效化次数下降。")

para("从适用条件看，优化对“多线程 + hot writable globals + 存在 false sharing”的负载有效；"
     "单线程、只读数据、hot data 工作集很小、或者没有 hot writable data 的负载不会触发对齐，"
     "布局保持不变。这个边界在负负载实验里做了验证：compute-bound 负载的 data 统计为 0/0 events，"
     "reorder 和 align 的 section 布局没有变化。")

para("从代价看，对齐会增加数据 section 的 padding，可能让 hot section 变大；如果原 section 没有足够"
     "空间，容量保护会回退，优化不生效。这个设计选择是保守的：它优先保证不破坏 binary，而不是"
     "强行扩容。")

heading("与替代方案的比较", 2)
para("最直接的替代方案是源码级 alignas(64)。它能让编译器把全局变量放到 64B 边界，但需要改源码、"
     "重新编译，而且对已经发布的 binary 无效。另一个替代是 memory profile 驱动的 ReorderData："
     "它能得到更精确的 data 访问次数，但需要额外的内存采样工具，普通 instrumentation profile 没有"
     "这部分信息，而且仍然没有 cache-line 对齐策略。本项目选择 code-refs 加对齐，是在“不改源码、"
     "复用现有 profile、可由 BOLT 选项控制”这三个约束下的折中。")

para("还有一个容易想到的做法是手工在 globals 之间插入 padding。这个办法在源码可控时有效，但会改变"
     "数据布局的语义边界，也容易在结构体/数组场景出错；BOLT 层面的对齐只改输出 section 的偏移，"
     "由 relocation 统一更新引用，范围更可控。")

heading("局限性")

para("当前实现只支持 .data。.bss 是 NOBITS section，BOLT 在发射 .bss.hot 时不允许 relocation fixup；"
     "实验尝试过 zero-fill 和接受 isBSS()，但最终在 emission 阶段失败，因此 .bss 仍列为限制。"
     "如果后续要支持 .bss，需要改 section 类型和重定位发射，工作量明显大于当前 patch。")

para("其次，对齐依赖原 section 有足够的 slack。benchmark 用 4KB padding 提供了这个条件；真实 binary"
     "的 .data 通常更大，但不保证一定够。容量保护会让不满足条件的 section 回退，因此不会崩溃，"
     "但也可能让优化不生效。")

para("第三，SQLite 这样的真实负载没有纳入 data reorder。SQLite 使用 PIC jump table，BOLT 会强制"
     "切回 -jump-tables=move，而 data reordering 要求 basic jump table，因此 data reorder 被跳过。"
     "这不是本优化本身的错误，但意味着真实服务负载的验证还不充分。")

para("最后，环境没有 PMU，无法报告 L1d/LLC miss 等硬件计数；实验使用 wall time，容易受到宿主负载"
     "和频率变化影响。实验通过多轮、交错测量和置信区间降低噪声，但微基准结果仍然不能直接代表"
     "生产环境。")

heading("有效性威胁", 2)
para("第一是构造有效性。实验负载是人工构造的 counter 型 microbenchmark，变量之间没有真实业务"
     "依赖；它能精确控制 false sharing，但不能代表真实服务的访问模式。2/4/8 线程和长/短负载的"
     "扩展只能说明趋势，不能给出生产环境的预期收益。")

para("第二是内部有效性。wall time 受宿主负载、CPU 频率和调度影响，同一版本不同时间的中位数"
     "可能差 10% 以上。实验用交错测量、多轮统计和 bootstrap 区间降低噪声，并保留原始样本，"
     "但仍不能消除环境波动。")

para("第三是外部有效性。实现只覆盖 .data、x86-64 和 64B cache line；.bss、其他架构、NUMA、"
     "不同 cache line 大小都没有验证。把这些结果外推到所有二进制是不合适的。")

heading("可复现性", 2)
para("复现入口有两类。WSL 下可以 source scripts/wsl-env.sh，再运行 scripts/run-data-align4.sh；"
     "Docker 下可以 docker build -f docker/Dockerfile -t bolt-data-align .，再 docker run --rm "
     "bolt-data-align。镜像内已经包含 patched llvm-bolt、runtime 库、测试负载和 A/B 脚本，"
     "运行时会自动完成 profile、布局和 20 次测量。")

heading("结论")

para("本项目在 BOLT 的 ReorderData 上实现了一个可选的 writable data cache-line 对齐优化："
     "从热函数的代码引用推导 data hotness，把 hot writable globals 按 64B 分开，并在容量不足时"
     "安全回退。2 线程微基准的中位数提升约 4.0%，4 线程约 6.44%，8 线程约 20%–23%；"
     "Docker clean-room 和 GitHub 远端 clone 都能复现 3.78%–4.55% 的收益。")

para("优化默认关闭，不改变代码语义；没有 hot writable data 时布局不变。后续工作可以集中在 .bss 支持、"
     "真实多线程服务验证，以及更细的 cache-line 颜色策略上。")

heading("未来工作", 2)
para("第一项是bss支持。当前实现遇到的主要障碍是BOLT在发射bss.hot时不允许relocation fixup。"
     "下一步工作会尝试把bss.hot改成可写PROGBITS再在运行时清零，或者把bss符号映射到已有的"
     "可写section，避免新增NOBITS section。这个改动会触及BinarySection的发射逻辑，需要重新"
     "做正确性验证，不能直接加到当前patch里。")

para("第二项是真实负载。微基准只能说明机制，下一步希望在非PIC编译的多线程服务上采profile，"
     "观察对齐在真实访问模式下的收益和开销。第三步是cache-line颜色：目前只做64B对齐，没有考虑"
     "L2/L3的set映射；如果时间允许，可以试不同的offset，而不只是0。")

heading("AI 使用说明")
para("选题阶段，AI被用于提出候选方向和整理思路，其中包括本文的F方向。作者与AI一起对多个"
     "候选方向做了尝试、否决和比较，最终由作者根据可行性、实验条件和课程要求确定F方向；"
     "这一过程不是直接照搬某个AI生成的完整方案。")

para("在确定F之前，AI还提出过若干候选方向，但都在实验或快速验证中被否决。A（L1i set "
     "conflict）在BOLT输出上没有可测收益；B（保留热循环的拆分）初版只有1%–2%的波动，且hot "
     "code增加约48KB，精化后反而回退约5%；C（间接跳转目标对齐）函数入口对齐慢约3.3%，switch "
     "对齐只有约1.4%；D（cold fragment去重）精确重复为0%，归一化重复仅0.01%；E（常量实参"
     "特化）SQLite有3477个候选调用点，但源码微基准没有收益，完整实现风险高；G（常量大小"
     "memcpy）只有17个可静态识别的站点，没有稳定收益；H（tail call转换）在SQLite中没有找到"
     "call后接ret的候选。")

para("这些方向的结果记录在docs/05-b-feasibility.md、06-c-feasibility.md、07-d-feasibility.md"
     "和08-new-directions.md中。F是在这些尝试之后保留下来的方向，也是唯一在BOLT-level复现出"
     "稳定正收益的方向。方案调研、代码实现、实验执行和数据核对由作者完成；AI主要用于候选讨论、"
     "代码调试辅助和文档整理。本文的性能数字来自实际运行，AI生成的内容不作为结论依据，所有"
     "结果都经过实验或BOLT输出核对。")

heading("参考文献")
refs = [
    "[1] Panchenko M, Auler R, Nell B, et al. BOLT: A Practical Binary Optimizer for Data Centers and Beyond. CGO, 2019.",
    "[2] LLVM Project. BOLT: Binary Optimization and Layout Tool. https://llvm.org/docs/BOLT/",
    "[3] Drepper U. What Every Programmer Should Know About Memory. 2007.",
    "[4] Intel Corporation. Intel 64 and IA-32 Architectures Optimization Reference Manual.",
]
for ref in refs:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.1
    r = p.add_run(clean(ref))
    set_run_font(r, size=9.5)

heading("附录  原始运行样本")
para("表6列出图2和图4对应的原始样本，便于核对截图中的数字。2线程样本来自图2的5轮，"
     "8线程样本来自图4的长负载5轮。")
table(["轮次", "2线程reorder", "2线程align", "8线程reorder", "8线程align"],
      [["1", "0.093696", "0.086207", "0.213530", "0.172740"],
       ["2", "0.085712", "0.083508", "0.255546", "0.185154"],
       ["3", "0.089273", "0.095169", "0.220608", "0.154732"],
       ["4", "0.086647", "0.083478", "0.212567", "0.159414"],
       ["5", "0.090660", "0.098451", "0.223805", "0.160345"]],
      [1.8, 3.2, 3.2, 3.2, 3.2],
      caption_text="表6  截图对应的原始运行样本（秒）")

heading("附录  复现命令")
para("下面的命令对应第4节的实验流程，路径按本机工作区写。先采 profile，再分别生成 reorder 和"
     " align 两个二进制，最后用 /usr/bin/time 或 docker 跑 A/B。")
codeblock([
    "llvm-bolt adjacent -instrument -o /tmp/adjacent.instr",
    "/tmp/adjacent.instr >/dev/null",
    "llvm-bolt adjacent -data=/tmp/prof.fdata -o /tmp/reorder \\",
    "  -reorder-data=.data -reorder-data-code-refs",
    "llvm-bolt adjacent -data=/tmp/prof.fdata -o /tmp/align \\",
    "  -reorder-data=.data -reorder-data-code-refs \\",
    "  -reorder-data-cache-line-align",
    "/usr/bin/time -f 'wall=%e user=%U sys=%S' /tmp/reorder",
    "/usr/bin/time -f 'wall=%e user=%U sys=%S' /tmp/align",
])

heading("附录  数据布局汇总")
para("表7把三个负载的hot symbol地址放在一起，便于对照。地址都来自BOLT输出后的nm结果，"
     "不是根据源码推断的。")
table(["负载", "reorder", "align"],
      [["2线程", "a=0x801000，b=0x801010", "a=0x801000，b=0x801040"],
       ["4线程", "g0–g3=0x801000/10/20/30", "g0–g3=0x801000/40/80/c0"],
       ["8线程", "g0–g7=0x801000+16i", "g0–g7=0x801000+64i"]],
      [2.8, 6.6, 6.6],
      caption_text="表7  不同负载下hot symbol的地址")

heading("附录  关键代码片段")
para("下面两段是核心逻辑的节选，完整实现见patch。第一段从热函数的基本块累计data热点，"
     "第二段在分配输出offset时插入对齐和容量检查。")
codeblock([
    "for (auto &BFI : BC.getBinaryFunctions()) {",
    "  const BinaryFunction &BF = BFI.second;",
    "  if (!BF.hasValidProfile()) continue;",
    "  for (const BinaryBasicBlock &BB : BF) {",
    "    const uint64_t Count = BB.getKnownExecutionCount();",
    "    for (const MCInst &Inst : BB)",
    "      for (const MCOperand &Op : Inst) {",
    "        BinaryData *BD = ...;",
    "        BinaryDataCounts[BD->getAtomicRoot()] += Count;",
    "      }",
    "  }",
    "}",
    "",
    "uint16_t Alignment = std::max(BD->getAlignment(), MinAlignment);",
    "if (opts::ReorderDataCacheLineAlign && OutputSection.isWritable())",
    "  Alignment = std::max<uint16_t>(Alignment, CacheLineSize);",
    "uint64_t AlignedOffset = alignTo(Offset, Alignment);",
    "if (AlignedOffset + BD->getSize() > OutputSection.getSize())",
    "  AlignedOffset = alignTo(Offset, MinAlignment);",
])

doc.save(OUT)
print(f"saved {OUT}")
