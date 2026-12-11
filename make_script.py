"""Bilingual speaker script, formal register, two-part layout.

Part 1 holds the complete English script; Part 2 holds the complete Chinese
script. Page markers stay in so the speaker knows when to advance.
"""
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
DOCS = BASE / "docs"
WEB = BASE / "web"
FIG = BASE / "figures"

import ast
import re
from pptx import Presentation
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.oxml.ns import qn

DECK = str(DOCS / "MAEG5735_Project_Report.pptx")
prs = Presentation(DECK)

TITLES = [
    "封面",
    "路线图",
    "Why now — 设施迁往更难的地方",
    "控制缺口 — 继电器恒温器",
    "文献综述 — 四类控制器",
    "方案 — 用规则替代模型",
    "系统设计 — 一条闭环",
    "理论(1) — 隶属函数",
    "理论(2) — 规则与推理",
    "实现 — 硬件与验证",
    "结果(1) — 温度跟踪",
    "结果(2) — 精度、能耗、磨损",
    "核心影响",
    "结论",
    "参考文献",
    "演示链接",
]

ZH = [
    "本次汇报将模糊逻辑应用于温室气候控制。",
    "汇报共分六个部分，时长三分钟。",
    "首先看需求。气候控制设施正迁往内蒙古、巴塔哥尼亚等寒冷且多变的地区，而这些地点同样存在耦合与模型缺失问题；小型温室可以低成本地复现这两种条件。",
    "这些地点目前仍在使用继电器恒温器：两到三开的超调、频繁启停，且没有可供整定的模型。",
    "为什么不直接用 PID？因为它需要为每栋温室建立模型，而模糊逻辑只需要二十五条规则。",
    "由此得到方案：两个耦合回路，在数字孪生上完成验证。",
    "连接方式如下：一块 ESP32、三十秒的控制周期、一个硬件互锁。",
    "在控制器内部，每个变量由五个三角隶属函数描述。",
    "这些隶属函数输入规则库，推理依次为模糊化、触发、聚合与去模糊化。",
    "成本是多少？八十美元的硬件，七十二小时内完成测试。",
    "接下来看结果。继电器控制器持续振荡，PID 在阶跃后出现振铃，模糊控制器在整个冷锋过程中保持设定值。",
    "具体数字：温度 RMSE 为 0.41 K，继电器方案为 0.61 K；能耗减半，执行器行程下降 82%。",
    "从运营角度看：能耗减半，执行器寿命延长至三倍。",
    "最后总结：它达到整定 PID 的控制精度，同时能耗更低、磨损更小，尽管评估基于仿真。",
    "参考文献。",
    "最后是链接：演示视频与源代码见最后一页。谢谢。",
]

QNA = [
    ("为什么不用 PID？它精度差不多。",
     "PID 的精度确实接近，但其前提是为每栋温室整定增益，而这在中小规模种植场景中通常"
     "不具备条件。模糊控制以可读规则替代该过程，并在能耗与磨损上分别取得 5% 与 28% 的"
     "改善。"),
    ("这些数字是否来自实测？",
     "不是。数据来自经标定的仿真模型，三种控制器共享同一条天气曲线、同一噪声序列与同一"
     "冷锋扰动，因此对比是公平的。代码与原始数据均可复现。"),
    ("规则是如何确定的？",
     "规则来自操作经验，按对称的 5×5 结构组织，保证每条规则都能被独立解释。这是相对"
     "神经网络的主要优势。"),
    ("为什么不直接在数据中心验证？",
     "温室是最小的可复现系统，耦合、大惯性与剧烈扰动三种失效可在 100 平方米内同时出现，"
     "验证成本最低。规则库可平移至机房或冷库，仅需重设论域与三处增益。"),
    ("节能 49% 是如何计算的？",
     "以四个执行器的额定功率乘以占空比，对三十秒步长积分并在七十二小时内求和，原始数据"
     "见 sim_results.json。"),
]

TOP = 2.5
WPS = 1.5

def load_english_notes():
    """English script per slide. Prefer the deck notes, but the deck no longer
    carries them, so fall back to the NOTES list in build_deck.py."""
    got = []
    for s in prs.slides:
        full = s.notes_slide.notes_text_frame.text.strip() if s.has_notes_slide else ""
        got.append(full.split("\n\n")[0].strip())
    if any(got):
        return got
    tree = ast.parse(open(BASE / "build_deck.py", encoding="utf-8").read())
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if getattr(t, "id", "") == "NOTES":
                    return ast.literal_eval(node.value)
    raise SystemExit("cannot locate NOTES in build_deck.py")


EN_NOTES = load_english_notes()

rows = []
cum = 0.0
for i, s in enumerate(prs.slides):
    nt = EN_NOTES[i] if i < len(EN_NOTES) else ""
    w = len(re.findall(r"[A-Za-z'-]+", nt))
    dur = TOP + w / WPS
    rows.append((i, w, nt, cum, cum + dur))
    cum += dur

total = sum(r[1] for r in rows)
print("words:", total, "| planned duration: %.0f s" % cum)


def stamp(sec):
    return "%d:%02d" % (int(sec) // 60, int(sec) % 60)


# --------------------------------------------------------------------------- #
# Markdown
# --------------------------------------------------------------------------- #
md = []
md.append("# 3 分钟演示讲稿\n")
md.append("对应 `Fuzzy_Greenhouse_Project_Report.pptx`，共 16 页。\n")
md.append("**Part 1 为完整英文讲稿（正式演讲使用），Part 2 为完整中文讲稿。**"
          "两部分按页平行，页码标记用于提示翻页。\n")
md.append("英文 %d 词。按非母语 90 词/分计，纯讲述约 %d 秒；每页另留 2.5 秒翻页，"
          "合计 %s，距 3 分钟尚有约 %d 秒缓冲。\n"
          % (total, int(total / WPS), stamp(cum), int(180 - cum)))

md.append("## 节奏卡\n")
md.append("| 时间 | 页 | 内容 | 词数 |")
md.append("|---|---|---|---|")
for i, w, nt, st, en in rows:
    md.append("| %s–%s | P%02d | %s | %d |" % (stamp(st), stamp(en), i + 1, TITLES[i], w))
md.append("")

md.append("---\n")
md.append("# Part 1 · English Script\n")
for i, w, nt, st, en in rows:
    md.append("**P%02d**  %s  \n*(%s)*\n" % (i + 1, nt, stamp(st)))

md.append("---\n")
md.append("# Part 2 · 中文讲稿\n")
for i, w, nt, st, en in rows:
    md.append("**P%02d**  %s  \n*(%s)*\n" % (i + 1, ZH[i], stamp(st)))

md.append("---\n")
md.append("## 超时应急方案\n")
md.append("若讲到 P11 时已超过 2:00，按以下顺序删减：\n")
md.append("- **P08** 仅保留 “five triangular membership functions”，不作展开")
md.append("- **P09** 仅保留 “twenty-five rules”，不逐项列举四步")
md.append("- **P10** 整页跳过，直接进入结果页\n")
md.append("上述三处可压缩约 18 秒。\n")

md.append("## 附：可能被追问的问题\n")
for q, a in QNA:
    md.append("**Q: %s**\n" % q)
    md.append("A: %s\n" % a)

open(DOCS / "Presentation_Script_CN_EN.md", "w", encoding="utf-8").write("\n".join(md))
print("markdown written")

# --------------------------------------------------------------------------- #
# Word
# --------------------------------------------------------------------------- #
doc = Document()
sec = doc.sections[0]
sec.top_margin = Cm(2.0)
sec.bottom_margin = Cm(2.0)
sec.left_margin = Cm(2.2)
sec.right_margin = Cm(2.2)

style = doc.styles["Normal"]
style.font.name = "Arial"
style.font.size = Pt(10.5)
style.element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")

GREEN = RGBColor(0x2D, 0x6A, 0x4F)
GREY = RGBColor(0x55, 0x66, 0x5E)
DARK = RGBColor(0x0B, 0x2F, 0x24)
RED = RGBColor(0xB0, 0x3A, 0x2E)


def para(text, size=10.5, bold=False, color=None, italic=False,
         space_before=0, space_after=4, font="Arial", eastasia="微软雅黑",
         indent=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.first_line_indent = indent if indent else None
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.name = font
    r._element.rPr.rFonts.set(qn("w:eastAsia"), eastasia)
    if color:
        r.font.color.rgb = color
    return p


para("3 分钟演示讲稿", size=20, bold=True, color=DARK, space_after=2)
para("Fuzzy Logic Adaptive Climate Control for an Automated Greenhouse",
     size=11, color=GREY, italic=True, space_after=10)
para("对应 PPT 16 页。Part 1 为完整英文讲稿，用于正式演讲；Part 2 为完整中文讲稿。"
     "两部分按页平行，页码标记用于提示翻页。", size=9.5, color=GREY, space_after=4)
para("英文 %d 词，按非母语 90 词/分计，纯讲述约 %d 秒；每页另留 2.5 秒翻页，"
     "合计 %s，距 3 分钟尚有约 %d 秒缓冲。"
     % (total, int(total / WPS), stamp(cum), int(180 - cum)),
     size=9.5, color=GREY, space_after=14)

para("节奏卡", size=14, bold=True, color=GREEN, space_before=6, space_after=6)
tbl = doc.add_table(rows=1, cols=4)
tbl.style = "Light Grid Accent 1"
hdr = tbl.rows[0].cells
for j, h in enumerate(["时间", "页", "内容", "词数"]):
    hdr[j].text = ""
    r = hdr[j].paragraphs[0].add_run(h)
    r.font.size = Pt(9)
    r.font.bold = True
for i, w, nt, st, en in rows:
    cells = tbl.add_row().cells
    vals = ["%s–%s" % (stamp(st), stamp(en)), "P%02d" % (i + 1), TITLES[i], str(w)]
    for j, v in enumerate(vals):
        cells[j].text = ""
        r = cells[j].paragraphs[0].add_run(v)
        r.font.size = Pt(9)

# ---- Part 1
para("Part 1 · English Script", size=17, bold=True, color=DARK,
     space_before=20, space_after=2)
para("Spoken version. Page markers indicate when to advance the slide.",
     size=9, color=GREY, italic=True, space_after=10)
for i, w, nt, st, en in rows:
    para("P%02d · %s · %s" % (i + 1, TITLES[i], stamp(st)),
         size=8.5, bold=True, color=GREEN, space_before=8, space_after=2)
    para(nt, size=11.5, space_after=4)

# ---- Part 2
doc.add_page_break()
para("Part 2 · 中文讲稿", size=17, bold=True, color=DARK,
     space_before=0, space_after=2)
para("与 Part 1 逐页对应，可用于理解与记忆。", size=9, color=GREY,
     italic=True, space_after=10)
for i, w, nt, st, en in rows:
    para("P%02d · %s · %s" % (i + 1, TITLES[i], stamp(st)),
         size=8.5, bold=True, color=GREEN, space_before=8, space_after=2)
    para(ZH[i], size=12, font="微软雅黑", space_after=4)

# ---- appendix
para("超时应急方案", size=14, bold=True, color=RED, space_before=20, space_after=6)
para("若讲到 P11 时已超过 2:00，按以下顺序删减：", size=10.5, space_after=3)
for line in ["P08 · 仅保留 five triangular membership functions，不作展开",
             "P09 · 仅保留 twenty-five rules，不逐项列举四步",
             "P10 · 整页跳过，直接进入结果页"]:
    p = para(line, size=10.5, space_after=2)
    p.paragraph_format.left_indent = Cm(0.6)
para("上述三处可压缩约 18 秒。", size=10, color=GREY, space_before=4, space_after=6)

para("附录 · 可能被追问的问题", size=14, bold=True, color=DARK,
     space_before=16, space_after=6)
for q, a in QNA:
    para("Q: " + q, size=10.5, bold=True, color=GREEN, space_before=6, space_after=2)
    para("A: " + a, size=10, space_after=4)

doc.save(DOCS / "Presentation_Script_CN_EN.docx")
print("docx saved")
