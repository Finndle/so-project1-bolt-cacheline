#!/usr/bin/env python3
"""Build the 2026-12 design report with a plainer graduate-student voice."""
from pathlib import Path
from datetime import datetime, timezone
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
OUT = ROOT / "BOLT-cacheline-design.docx"
FIG = ROOT / "figures" / "fig-pipeline.png"
TERM_FIG = ROOT / "figures" / "screenshot-2thread-time.png"
ADDR_FIG = ROOT / "figures" / "screenshot-addresses.png"
FIG8 = ROOT / "figures" / "screenshot-8thread-long.png"
DOCKER_FIG = ROOT / "figures" / "screenshot-docker.png"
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
    hdr.paragraph_format.tab_stops.add_tab_stop(Cm(6.2))
    hdr.paragraph_format.tab_stops.add_tab_stop(Cm(10.8))
    r = hdr.add_run("姓名：葛逸涛")
    set_run_font(r, size=9)
    r = hdr.add_run("\t学号：51290713114")
    set_run_font(r, size=9)
    r = hdr.add_run("\t《系统优化》课程项目")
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


def para(text, first_line=True, size=10.5, bold=False,
         align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=6, indent=True):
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
    p = doc.add_paragraph(style=f"Heading {level}")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(clean(text))
    set_run_font(r, east="黑体", size=14 if level == 1 else 12, bold=True,
                 color=(0x24, 0x29, 0x2E))
    return p


def caption(text):
    text = clean(text)
    m = re.match(r"^([图表])\s*(\d+)\s*(.*)$", text)
    if m:
        text = f"{m.group(1)}{m.group(2)} {m.group(3)}"
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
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


def cell_border(cell, edge, sz=None):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)
    el = borders.find(qn(f"w:{edge}"))
    if el is None:
        el = OxmlElement(f"w:{edge}")
        borders.append(el)
    if sz is None:
        el.set(qn("w:val"), "nil")
    else:
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")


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
    # Three-line table: thick top/bottom, medium header rule, no vertical rules.
    for i, row in enumerate(t.rows):
        for cell in row.cells:
            for edge in ("top", "left", "bottom", "right"):
                cell_border(cell, edge, None)
            if i == 0:
                cell_border(cell, "top", 12)
                cell_border(cell, "bottom", 8)
            if i == len(t.rows) - 1:
                cell_border(cell, "bottom", 12)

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

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(10)
r = p.add_run(clean("BOLT中writable data的cache-line对齐优化"))
set_run_font(r, size=20, bold=True)

heading("1 问题描述")
heading("1.1 问题背景", 2)
para("BOLT是LLVM的后链接优化器。它利用程序运行时采到的profile调整代码布局、函数拆分和"
     "数据布局，目标是在不改源码的情况下改善指令缓存、分支预测和数据访问行为。数据布局"
     "这部分主要落在ReorderData：它按数据访问热度重排section，把hot data放到更紧凑的位置。")
para("从实现上看，ReorderData先为指定section建立BinaryData到访问次数的映射，再按次数或"
     "函数归属排序，最后调用setSectionOrder()把hot symbol复制到新的输出section。这个过程"
     "对代码布局没有影响，适合作为数据布局优化的切入点；但它的输入完全依赖profile的质量，"
     "尤其是data访问次数。如果profile里没有data信息，排序就退化成全cold，优化也就不会发生。")
heading("1.2 问题与限制", 2)
para("多线程程序里有一类问题不容易被这种重排发现。两个逻辑上独立的writable globals如果"
     "恰好落在同一条64B cache line上，两个线程分别更新它们时，CPU仍然会争用同一条cache line。"
     "每次写操作都会让另一个核心的cache line失效，这就是false sharing。此时变量虽然“独立”，"
     "性能却互相拖累。BOLT主线已经有ReorderData，但存在两个限制：data hotness主要来自memory "
     "profile；普通的instrumentation profile只有分支和调用信息，没有data access信息，因此"
     "data统计经常是0/0 events。即使知道哪些data是hot，ReorderData也只使用普通对齐，没有"
     "cache-line对齐策略。主线源码里只有一句TODO注释，提示可以增加cache-line对齐，但没有实现，"
     "也没有对应选项。")
heading("1.3 本文目标", 2)
para("这个项目想补的正是这两个缺口：从热函数的代码引用推导writable data的hotness，再把hot "
     "writable globals按64B cache line分开。优化必须由BOLT选项显式开启；选项关闭时保持原布局，"
     "不能带来功能或性能回退。需要说明的是，这是一个保守的、面向instrumentation profile的"
     "近似方案，不是要替代memory profile驱动的数据重排。")

heading("2 优化设计")
heading("2.1 总体思路", 2)
para("设计上不想改ReorderData原有的排序框架，只在两个地方加信息：一是hotness从哪里来，"
     "二是输出offset怎么排。前者决定哪些data值得动，后者决定它们之间留多大间距。这样改动"
     "面小，也便于和主线行为对照。")
para("整体流程仍然沿用BOLT的profile：先对原始binary做instrumentation，跑一次负载得到"
     "fdata，再用同一份profile分别生成reorder和align两个版本。两个版本的唯一区别是align"
     "额外打开cache-line对齐。这样比较的是布局差异，不是profile差异。")
figure(FIG, 15.0, "图1  数据处理流程：profile提供执行次数，代码引用提供data热度，最后做对齐和容量保护")

heading("2.2 代码引用热度", 2)
para("实现上新增了assignCodeRefData()。它遍历BinaryContext中所有带有效profile的函数，对每个"
     "基本块取getKnownExecutionCount()，再扫描基本块内指令的data symbol操作数。对于每个"
     "操作数，通过MIB取出目标symbol，映射到BinaryData，并把基本块执行次数累加到该BinaryData"
     "的atomic root上。这样一个被热循环引用的全局变量会得到很高的计数，而被冷函数引用的变量"
     "计数很低。")
para("这一过程不依赖memory profile，因此可以直接使用BOLT instrumentation产生的fdata；它也"
     "不需要修改profile格式或运行时库，对现有BOLT流程的侵入较小。局限也很明显：代码引用只能"
     "说明“这个data被热代码访问”，不能区分读和写，也不能给出精确的访问次数。好在它比0/0 "
     "events有用，而且不需要额外的PMU或内存采样工具。")

heading("2.3 对齐与容量保护", 2)
para("在setSectionOrder()中，对每个待排的BinaryData先计算原始alignment，再取它与MinAlignment"
     "的较大值。如果开启了cache-line-align，且当前section是writable，则把alignment提高到"
     "cache-line-size（默认64）。随后用alignTo()计算输出offset。")
para("这里有一个必须提前处理的边界：对齐会增加padding，整段hot data可能放不进原来的输出"
     "section。BOLT的section内容和relocation检查都假设offset在section内，直接越界会触发断言。"
     "因此代码在逐个分配offset之前，先按cache-line alignment估算整段需要的大小；如果达到或"
     "超过OutputSection.getSize()，就关闭这个section的cache-line对齐，所有符号按原有alignment排列。"
     "这样不会出现“前面的padding已经写入、后面的符号却越界”的情况；容量足够的section才启用"
     "对齐，容量不足时整段退回普通布局。这个检查是section级的，不是只对当前符号做一次回退。")
para("整个改动只影响数据section的输出位置，不修改指令、寄存器或调用约定。数据引用仍然通过"
     "BOLT的relocation机制更新，因此语义不变。容量边界的实际验证放在第4章，和正确性、"
     "无回退一起说明。")

heading("3 实现细节")
heading("3.1 代码改动与选项", 2)
para("最终提供三个选项：--reorder-data-code-refs打开代码引用热度；--reorder-data-cache-line-align"
     "打开cache-line对齐；--reorder-data-cache-line-size指定对齐大小，默认64。前两个是布尔"
     "开关，默认关闭；cache-line-size只在align开关打开时生效。三者都要求显式指定-reorder-data"
     "才会进入新的布局逻辑。")
para("代码修改集中在bolt/include/bolt/Passes/ReorderData.h和bolt/lib/Passes/ReorderData.cpp，"
     "另外新增了一个lit测试bolt/test/reorder-data-cache-line-align.c及其profile输入。测试用"
     "两个hot globals和一个4KB padding构造section slack，检查BOLT输出中两个symbol的地址相差"
     "64B。patch可以在固定的BOLT commit上通过git apply --check。")

heading("3.2 对齐预排与回退", 2)
para("对齐不是逐个符号独立决定的。setSectionOrder()在真正写offset之前，先按输出顺序遍历所有"
     "可重排的hot符号，用cache-line alignment模拟一遍：每遇到一个符号，先把当前offset向上对齐，"
     "再加上符号大小，得到新的结束位置。这个过程只算大小，不修改BinaryData。如果模拟结束位置"
     "达到或超过OutputSection.getSize()，说明整段放不下，就关闭这个section的cache-line对齐，"
     "所有符号都按原alignment排列。")
para("这样处理的原因是末尾还有重定位要求。以两个8B热点变量为例：第一个放在偏移0，第二个按"
     "64B对齐放在偏移64，结束偏移是72。若section正好72B，虽然数据本身刚好填满，但末尾重定位"
     "要求偏移严格小于section大小，所以必须回退；把section加到73B，留出1B余量后，第二个变量"
     "才能安全地放在64，地址间距变成64B。这个临界行为在第4.4节用72B和73B两个用例做了回归。")

heading("4 实验验证")
heading("4.1 环境与基线", 2)
para("实验在WSL2 Ubuntu22.04上完成，使用8个可用的vCPU。BOLT是从LLVM24.0.0git源码构建的"
     "Release版本，带assertions；LLVM/BOLT commit为5bd538799a5dccc133375554b279cb5f34e772d5。"
     "依据课程要求，实验固定使用2026年11月2日的LLVM主线快照5bd538799a5d。后续main继续推进"
     "（2026-12-10查新时已到406979eec14a），本文实测数据均来自该固定快照，没有在后续main上"
     "重编。由于环境没有暴露PMU，perf stat不能使用，因此"
     "实验统一使用BOLT instrumentation profile和程序内部的CLOCK_MONOTONIC wall time。")

heading("4.2 负载", 2)
para("微基准包含2、4、8三个线程版本。2线程版本有两个8B volatile globals，两个线程分别更新"
     "一个；4线程和8线程版本分别有4个和8个globals，每个线程更新一个。各线程尝试绑定到不同"
     "CPU，并通过共享的start_flag控制计算开始；各版本采用固定循环次数，以保持计算工作量一致。"
     "线程创建、启动同步及回收的计时口径见第4.3节。另一个版本是"
     "单线程边界：两个hot globals分别由两个noinline函数更新，用来观察“对齐触发但没有共享写”"
     "时会发生什么。")
para("每个负载在.data末尾保留一段padding，用来给hot section的扩容留出余量；没有这段padding"
     "时，容量保护会关闭这个section的对齐，程序仍然可以正常运行。对比的两个版本是reorder"
     "和align：两者使用同一份profile、同一个BOLT pipeline，唯一区别是align版本额外打开"
     "-reorder-data-cache-line-align。")

heading("4.3 测量与统计", 2)
para("每个版本运行20到50次，报告20次或30次的中位数和均值；对2线程主结果额外用bootstrap估计"
     "中位数提升的95%置信区间。为了避免某一版本总是落在高负载时段，实验采用交错测量：每一轮"
     "按reorder、align的顺序各跑一次。长负载每线程100M次更新，跑5轮，单轮时间更长，用来看"
     "逐轮方向；单线程边界跑了100轮，因为它的差异较小，需要更多样本。")
para("为了让reorder和align的差异只来自数据布局，实验固定了以下条件：同一份原始binary、同一份"
     "profile、同一个BOLT pipeline、同一组编译选项；每轮测量之间不并行跑其他实验，避免宿主"
     "负载互相干扰。线程通过pthread_setaffinity_np发出绑核请求，但程序没有检查返回值；如果"
     "调度器拒绝绑定，实际CPU可能变化。两线程负载在pthread_create之前开始计时，两个create"
     "返回后设置start_flag，join后停止，因此计时包含线程创建、启动同步和回收，不是纯循环"
     "耗时。指标上同时记录程序内部的CLOCK_MONOTONIC和GNU time的wall/user/sys，前者用于统计，"
     "后者用于确认程序确实在用户态执行、没有异常的系统调用。")
para("各负载的规模和采样量如下：2线程每线程50M次、30轮；4线程短负载每线程25M次、20轮；"
     "4线程长负载每线程100M次、5轮（只保留汇总值）；8线程短负载每线程10M次、两组各20轮；"
     "8线程长负载每线程100M次、5轮；单线程两个函数各50M次、100轮。原始记录在"
     "results/raw/false-sharing-matrix-2026-11-19.csv、false-sharing-4threads-2026-11-24.csv、"
     "false-sharing-8threads-2026-11-25.csv、false-sharing-8threads-2-2026-11-25.csv和"
     "one-thread-100-2026-12-10.txt中。")

heading("4.4 正确性与无回退", 2)
para("正确性检查分三层。第一层是输出值：benchmark会打印所有globals的最终和，reorder和align"
     "两个版本必须一致。第二层是布局：用nm/readelf检查hot symbol的地址，确认align版本确实"
     "相差64B，而reorder版本仍然相邻。第三层是容量边界：用160B、72B和73B三个小节区用例，"
     "确认整段放不下时回退、留出1B余量时对齐。")
para("容量边界的三个用例都来自同一组benchmark。5个hot globals、.data只有160B时，整段放不下，"
     "代码关闭该section的对齐，地址保持紧凑；2个hot globals、.data为72B时正好等于对齐后的总"
     "大小，也关闭对齐；同一程序把.data加到73B，留出1B余量后才真正对齐，两个符号间距变为"
     "64B。三种情况BOLT都正常退出，程序输出与关闭对齐时一致，没有触发addRelocation的越界"
     "断言。")
para("无回退还检查了两类边界。单线程下两个hot globals分别由两个noinline函数更新：对齐会"
     "触发，a、b地址从0x801000/0x801010变为0x801000/0x801040，但两个核之间没有共享写，"
     "false sharing收益不存在。100轮交错测量的中位数是0.1592s对0.1594s，bootstrap95%区间"
     "为-0.40%–+0.42%，本单线程负载未观察到可测的性能回退。compute-bound负载没有hot "
     "writable globals，data统计为0/0 events，reorder和align的布局不变，10次测量的差异在"
     "噪声范围内。")

heading("4.5 2线程主结果", 2)
para("2线程下，reorder版本的a、b位于0x801000和0x801010，仍在同一条cache line；align版本把"
     "b放到0x801040，两者相差64B。30次交错测量的四组配置如表1。align相对reorder下降4.06%，"
     "相对base下降3.77%；align相对reorder的bootstrap95%区间为2.93%–5.17%。仅启用reorder时，"
     "两个变量的地址间距由8B增至16B，但仍位于同一条cache line；仅启用align而未启用code-refs时，"
     "地址间距保持8B。两种配置的耗时与base的差异均处于噪声范围内，说明收益来自代码引用热度"
     "分析与cache line对齐的共同作用。")
table(["配置", "code-refs", "align", "地址间距", "中位数"],
      [["base", "关", "关", "8B（0x404080/88）", "0.0897s"],
       ["reorder", "开", "关", "16B（0x801000/10）", "0.0900s"],
       ["alignonly", "关", "开", "8B（0x404080/88）", "0.0902s"],
       ["align", "开", "开", "64B（0x801000/40）", "0.0863s"]],
      [2.6, 2.2, 2.0, 4.2, 3.0],
      caption_text="表1  2线程四组配置的wall time")
para("表1的30轮交错测量是主结果；图2所示的两个版本各5次样本列在表2，按截图顺序并列，"
     "便于直接核对。", indent=True)
table(["轮次", "reorder（秒）", "align（秒）"],
      [["1", "0.093696", "0.086207"],
       ["2", "0.085712", "0.083508"],
       ["3", "0.089273", "0.095169"],
       ["4", "0.086647", "0.083478"],
       ["5", "0.090660", "0.098451"],
       ["中位数", "0.089273", "0.086207"]],
      [2.2, 4.4, 4.4],
      caption_text="表2  图2所示的两线程计时样本（秒，每版本5次）")
para("为了避免只给出一个汇总数字，图2是WSL中实际执行reorder和align两个binary的终端截图。"
     "每轮先打印程序内部测得的秒数，再由GNU time打印wall/user/sys；两种信息都来自同一次执行。"
     "截图中align的5次内部时间整体低于reorder，但单次仍有波动；这与表1的中位数方向一致，"
     "也说明为什么实验要报告多次统计而不是一次运行。")
figure(TERM_FIG, 14.8, "图2  2线程下adjacent.reorder5与adjacent.align4的time输出（每边5次）")

heading("4.6 线程规模与边界", 2)
para("把同样的方法应用到4线程和8线程后，收益随争用强度增加。4线程短负载的中位数从0.0419s"
     "降到0.0392s，约6.44%；把每线程提高到100M次后，5轮中位数从0.1757s降到0.1655s，约"
     "5.80%，每一轮align都更低。8线程版本两轮各20次，分别约20.07%和23.33%；长负载5轮的"
     "中位数从0.2206s降到0.1603s，约27.32%。表3汇总了不同规模和负载长度的对比。")
table(["负载", "reorder中位数", "align中位数", "提升"],
      [["1线程/2 globals", "0.1592s", "0.1594s", "≈0"],
       ["2线程", "0.0900s", "0.0863s", "4.0%"],
       ["4线程/4 globals", "0.0419s", "0.0392s", "6.44%"],
       ["4线程长负载（100M/线程）", "0.1757s", "0.1655s", "5.80%"],
       ["8线程/8 globals", "0.0222s", "0.0178s", "20.07%"],
       ["8线程（第二轮）", "0.0236s", "0.0181s", "23.33%"],
       ["8线程长负载（100M/线程）", "0.2206s", "0.1603s", "27.32%"]],
      [4.0, 3.8, 3.6, 2.2],
      caption_text="表3  线程规模与收益")
para("在本组构造负载中，更多线程的配置观察到更大收益：2、4、8线程把线程数、变量数和每线程"
     "迭代次数一起改了，因此不能把差异单独归因于线程数。8线程结果也只是微基准结果，不能直接"
     "外推到真实服务；它说明的是优化在强争用下的上限，而不是生产环境的平均收益。")
para("表3第一行是单线程边界，详细数据和结论见4.4；这里只保留汇总值，避免重复。")
para("8线程的差距在逐次运行里也能直接看到。图4是长负载（每线程100M次更新）的5轮A/B截图："
     "每一轮align都低于reorder，5次的中位数是0.220608s对0.160345s，提升27.32%。这个数字高于"
     "表3的20.07%，长负载下也观察到更大差异；一种解释是争用持续时间更长，但现有wall time和"
     "地址数据只能支持这种解释，不能单独证明因果关系。逐轮方向一致，没有出现align反而更慢的轮次。")
para("图3给出8线程版本的nm输出：reorder的g0–g7从0x801000开始，每16B一个，全部落在前"
     "两条cache line上；align的g0–g7从0x801000开始，每64B一个，每个global独占一条cache line。"
     "地址差就是对齐选项直接作用的结果。")
figure(ADDR_FIG, 14.2, "图3  8线程负载的nm输出：reorder相邻，align每64B一个symbol")

para("图4对应的8线程长负载5轮样本列在表4；最后一行的中位数就是27.32%的计算依据。",
     indent=True)
table(["轮次", "reorder（秒）", "align（秒）"],
      [["1", "0.213530", "0.172740"],
       ["2", "0.255546", "0.185154"],
       ["3", "0.220608", "0.154732"],
       ["4", "0.212567", "0.159414"],
       ["5", "0.223805", "0.160345"],
       ["中位数", "0.220608", "0.160345"]],
      [2.2, 4.4, 4.4],
      caption_text="表4  图4所示的8线程长负载样本（秒，每版本5次）")
figure(FIG8, 14.8, "图4  8线程长负载5轮A/B：中位数提升27.32%")

heading("4.7 cache-line大小", 2)
para("为了确认64B不是偶然选择，又在2线程负载上测试了64B、128B和256B三种对齐，每种20次。"
     "结果如表5。三种对齐都超过2%，128B略高但差异不大；64B是x86的标准cache line，也是数据"
     "膨胀最小的选择，因此作为默认值。")
table(["对齐大小", "提升"],
      [["64B", "3.42%"], ["128B", "3.89%"], ["256B", "3.68%"]],
      [5.0, 5.0],
      caption_text="表5  cache-line大小敏感性")

heading("4.8 Docker与复现", 2)
para("为了让结果可复现，项目提供了Dockerfile和run.sh。镜像内包含patched llvm-bolt、BOLT "
     "runtime库、测试负载和脚本；运行时会编译负载、采集profile、生成reorder/align两个binary，"
     "再跑20次A/B并检查输出值。直接构建、本地clean-room、GitHub远端clone构建和多轮hardening"
     "的结果在3.37%–5.00%之间，具体如表6。")
table(["环境", "提升"],
      [["直接Docker构建", "4.55%"],
       ["本地clean-room", "4.22%"],
       ["GitHub远端clean-room", "4.05%"],
       ["12-11复核", "3.37%"],
       ["hardening三轮", "3.78%–5.00%"]],
      [7.0, 5.0],
      caption_text="表6  Docker环境下的复现结果")
para("图5是另一轮hardening运行到第14–20轮时的尾部输出，命令中的镜像是"
     "bolt-data-align:hardening。每行三列分别是轮次、reorder时间、align时间；最后一行给出"
     "中位数和提升。这一轮的中位数是0.086385s对0.082895s，提升4.04%；同一镜像的"
     "results/raw/docker-tail-2026-12-01.txt记录为4.16%，说明不同轮次会有正常波动。")
figure(DOCKER_FIG, 14.8, "图5  bolt-data-align:hardening中的A/B尾部输出")

para("从仓库根目录复现时，可以先加载离线镜像再运行：docker load -i docker/bolt-data-align-slim.tar.gz，"
     "然后docker run --rm bolt-data-align:slimflat-final。运行结束会打印两版的最终值、nm地址和"
     "20轮中位数；最终值应一致，align的hot符号间距应为64B。容量边界的三个用例可以另外运行"
     "scripts/test-small-section.sh，脚本会直接断言72B回退、73B对齐和计算结果一致。")

heading("4.9 布局开销", 2)
para("对齐不是零成本。表7比较reorder和align两个输出的文件大小和section大小。align版本的文件"
     "只大了80B，hot .data从32B增到80B，.text完全不变；相对于4.2MB的BOLT输出，这部分开销"
     "可以忽略。但如果一个程序有大量hot writable globals，48B/符号的padding会累积，需要在"
     "收益和体积之间权衡。")
table(["指标", "reorder", "align", "差值"],
      [["文件大小", "4,204,304B", "4,204,384B", "+80B"],
       ["hot .data", "32B", "80B", "+48B"],
       ["data段总大小", "4,768B", "4,816B", "+48B"],
       [".text", "4,166B", "4,166B", "0"]],
      [4.5, 3.4, 3.4, 2.0],
      caption_text="表7  对齐带来的布局开销")

heading("4.10 讨论", 2)
para("从机制上看，这个优化解决的是“数据重排之后仍然共享cache line”的问题。只做reorder时，"
     "a和b仍然在0x801000/0x801010；cache line没有被分开，false sharing仍然存在。加上对齐后，"
     "b被放到0x801040，两个线程的写操作落在不同cache line上。地址布局和耗时结果符合减少"
     "false sharing的预期；由于没有PMU，本文没有直接测量cache一致性事件或无效化次数。")
para("从适用条件看，优化对“多线程+hot writable globals+存在false sharing”的负载有效；单线程、"
     "只读数据、没有共享写的负载不会获得false sharing收益。收益条件不是“工作集小”，而是多个"
     "线程频繁访问同一cache line上的独立对象，且至少有一方写入。"
     "但“不获益”不等于“不触发”：单线程下只要有hot writable globals，对齐仍会改变地址，表3"
     "第一行已经实测；此时100轮差异在噪声范围内。只读数据和compute-bound负载的data统计为"
     "0/0 events，布局才保持不变。这个区别说明触发条件由代码引用和writable section决定。")
para("从代价看，对齐会增加数据section的padding，可能让hot section变大；如果原section没有足够"
     "空间，容量保护会关闭这个section的对齐，优化对该section不生效。这个设计选择是保守的："
     "它优先保证不破坏binary，而不是强行扩容。")
para("和源码级alignas(64)相比，本文的方法不需要改源码、重新编译，对已经发布的binary也有效；"
     "和memory profile驱动的数据重排相比，它的hotness信号更粗，不能区分读写和精确访问次数，"
     "但不需要额外的采样工具，能和现有instrumentation profile配合。和手工在globals之间插"
     "padding相比，它只改输出section的偏移，由relocation统一更新引用，范围更可控。")

heading("5 局限性")
para("当前实现只支持.data。.bss是NOBITS section，BOLT在发射.bss.hot时不允许relocation fixup；"
     "实验尝试过zero-fill和接受isBSS()，但最终在emission阶段失败，因此.bss仍列为限制。如果"
     "后续要支持.bss，需要改section类型和重定位发射，工作量明显大于当前patch。")
para("其次，对齐依赖原section有足够的slack。benchmark用4KB padding提供了这个条件；真实binary"
     "的.data通常更大，但不保证一定够。容量保护会在整段放不下时关闭该section的对齐，不会"
     "留下部分padding，因此不会崩溃，但也可能让优化对该section不生效。")
para("第三，SQLite这样的真实负载没有纳入data reorder。SQLite使用PIC jump table，BOLT会强制"
     "切回-jump-tables=move，而data reordering要求basic jump table，因此data reorder被跳过。"
     "这不是本优化本身的错误，但意味着真实服务负载的验证还不充分。")
para("从有效性上看，实验负载是人工构造的counter型microbenchmark，变量之间没有真实业务依赖；"
     "它能精确控制false sharing，但不能代表真实服务的访问模式。wall time受宿主负载、CPU频率"
     "和调度影响，同一版本不同时间的中位数可能差10%以上；实验用交错测量、多轮统计和bootstrap"
     "区间降低噪声，并保留原始样本，但仍不能消除环境波动。实现只覆盖.data、x86-64和64B "
     "cache line；.bss、其他架构、NUMA都没有验证，也没有在不同硬件cache-line大小上重复。表5的"
     "64B/128B/256B只是同一平台上的参数实验，不能替代跨平台验证。把这些结果外推到所有"
     "二进制是不合适的。")

heading("6 结论")
para("本项目在BOLT的ReorderData上实现了一个可选的writable data cache-line对齐优化：从热函数"
     "的代码引用推导data hotness，把hot writable globals按64B分开，并在容量不足时安全回退。"
     "2线程微基准的中位数提升约4.0%，4线程约6.44%，8线程约20%–23%；Docker clean-room和"
     "GitHub远端clone都能复现3.37%–5.00%的收益。优化默认关闭，不改变代码语义；没有hot "
     "writable data时布局不变。")
para("这项工作仍然有限：真实服务负载、.bss支持和更细的cache-line颜色都还没有完成。下一步"
     "计划尝试把.bss.hot改成可写PROGBITS再在运行时清零，或者把.bss符号映射到已有的可写"
     "section，避免新增NOBITS section；同时希望在非PIC编译的多线程服务上采profile，观察对齐"
     "在真实访问模式下的收益和开销。如果时间允许，还可以试不同的offset，而不只是0，以考虑"
     "L2/L3的set映射。")

heading("AI 使用说明")
para("选题阶段，AI用于提出候选方向和整理思路，其中包括后来采用的cache-line对齐方向。围绕"
     "代码布局、数据布局和指令优化进行了多轮讨论，也尝试过热循环拆分、间接跳转对齐、cold "
     "fragment去重、常量实参特化、常量大小memcpy等方向；其中一些因为收益不稳定、候选点太少"
     "或实现风险高被放弃。最终结合BOLT主线TODO、实验条件和实现成本确定cache-line对齐方案；"
     "设计取舍、代码实现、实验执行和数据核对均在本项目中完成。具体过程记录在"
     "docs/05-b-feasibility.md至08-new-directions.md中。")
para("AI主要用于候选讨论、代码调试辅助和文档整理。本文的性能数字来自实际运行，AI生成的"
     "内容不作为结论依据；所有结果都经过实验或BOLT输出核对。")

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

heading("附录A  关键代码片段")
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
    "bool AlignData = opts::ReorderDataCacheLineAlign && OutputSection.isWritable();",
    "if (AlignData) {",
    "  uint64_t TestOffset = 0;",
    "  for (auto Itr = Begin; Itr != End; ++Itr) {",
    "    uint16_t A = std::max(Itr->first->getAlignment(), MinAlignment);",
    "    A = std::max<uint16_t>(A, CacheLineSize);",
    "    TestOffset = alignTo(TestOffset, A) + Itr->first->getSize();",
    "  }",
    "  if (TestOffset >= OutputSection.getSize())",
    "    AlignData = false;",
    "}",
    "",
    "uint16_t Alignment = std::max(BD->getAlignment(), MinAlignment);",
    "if (AlignData)",
    "  Alignment = std::max<uint16_t>(Alignment, CacheLineSize);",
    "Offset = alignTo(Offset, Alignment);",
])

cp = doc.core_properties
cp.author = "葛逸涛"
cp.last_modified_by = "葛逸涛"
cp.title = "BOLT中writable data的cache-line对齐优化"
cp.subject = "系统优化课程项目1设计文档"
cp.comments = "课程项目设计文档"
cp.revision = 4
cp.created = datetime(2026, 12, 10, 8, 0, 0, tzinfo=timezone.utc)
cp.modified = datetime(2026, 12, 10, 8, 0, 0, tzinfo=timezone.utc)

doc.save(OUT)
print(f"saved {OUT}")
