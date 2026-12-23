"""做示範用的 PowerPoint（內容與網頁版示範相同，全部虛構）。用法：python3 make_pptx.py 輸出.pptx"""
import sys
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

p = Presentation(); p.slide_width, p.slide_height = Inches(13.333), Inches(7.5)
FONT = "Microsoft JhengHei"


def style(run, size, bold=False, color="222222"):
    run.font.size, run.font.bold, run.font.name, run.font.color.rgb = Pt(size), bold, FONT, RGBColor.from_string(color)
    ea = run._r.get_or_add_rPr().makeelement(qn("a:ea"), {"typeface": FONT}); run._r.get_or_add_rPr().append(ea)


def text(s, x, y, w, h, lines, size=18, **k):
    tf = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame; tf.word_wrap = True
    for i, t in enumerate(lines):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); r = para.add_run(); r.text = t; style(r, size, **k)


def slide(title, notes):
    s = p.slides.add_slide(p.slide_layouts[5]); t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(.6), Inches(.35), Inches(12.1), Inches(.9)
    t.text_frame.text = ""; r = t.text_frame.paragraphs[0].add_run(); r.text = title; style(r, 30, True, "1F6346")
    s.notes_slide.notes_text_frame.text = notes
    return s


s = slide("客服部週報：四個專案的進度", "機器人專案卡在標註人力，主管可能會問要不要加人。")
rows = [("專案", "完成", "今天該到", "狀況"), ("客服機器人", "62%", "70%", "落後，標註人力不足"), ("退貨流程簡化", "88%", "80%", "下週試辦"),
        ("知識庫整理", "45%", "45%", "已收 180 篇"), ("電話轉接改版", "55%", "50%", "需求已確認")]
tb = s.shapes.add_table(5, 4, Inches(.6), Inches(1.6), Inches(12.1), Inches(4.2)).table
for i, r_ in enumerate(rows):
    for j, v in enumerate(r_):
        c = tb.cell(i, j); c.text = ""; r = c.text_frame.paragraphs[0].add_run(); r.text = v; style(r, 18, i == 0, "FFFFFF" if i == 0 else "222222")
text(s, .6, 6.2, 12, .7, ["四個專案只有客服機器人落後，差 8 個百分點。"], 20, bold=True, color="B8492F")

s = slide("本週工單", "週一最多，因為週末累積。未結的 50 件下週三前處理完。")
cd = CategoryChartData(); cd.categories = ["週一", "週二", "週三", "週四", "週五"]
cd.add_series("來件", (310, 265, 240, 225, 200)); cd.add_series("已結案", (295, 250, 235, 215, 185))
ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(.6), Inches(1.5), Inches(8), Inches(5.2), cd).chart
ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.font.size = Pt(14); ch.font.name = FONT
text(s, 9.1, 2.0, 3.8, 3.5, ["本週來件 1,240 件", "已結案 1,180 件", "未結 60 件"], 22, bold=True)

s = slide("機器人專案要怎麼追上", "希望今天決定。")
g = s.shapes.add_group_shape()
for x, head, lines in [(.6, "方案 A（建議）", ["加 1 位標註人力，做 2 週", "上線日維持 9/12"]), (6.9, "方案 B", ["不加人，延後 2 週", "上線日改成 9/26"])]:
    b = g.shapes.add_textbox(Inches(x), Inches(1.7), Inches(5.8), Inches(3)); b.fill.solid(); b.fill.fore_color.rgb = RGBColor.from_string("EAF2ED")
    tf = b.text_frame; tf.word_wrap = True; r = tf.paragraphs[0].add_run(); r.text = head; style(r, 24, True)
    for t in lines:
        r = tf.add_paragraph().add_run(); r.text = t; style(r, 20)
p.save(sys.argv[1])
