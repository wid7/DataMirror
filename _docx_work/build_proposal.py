from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


ROOT = Path(r"C:\Users\maengjinu\DataMirror")
SOURCE = Path(r"C:\Jinu\대학1학년2학기\오픈소스기초설계\제안서 및 보고서 양식(오픈소스기초설계).docx")
OUTPUT = ROOT / "DataMirror_오픈소스_프로젝트_제안서.docx"
DIAGRAM = ROOT / "_docx_work" / "system_flow.png"


def make_diagram():
    w, h = 1800, 300
    im = Image.new("RGB", (w, h), "white")
    draw = ImageDraw.Draw(im)
    font = ImageFont.truetype(r"C:\Windows\Fonts\malgun.ttf", 37)
    small = ImageFont.truetype(r"C:\Windows\Fonts\malgun.ttf", 26)
    labels = [
        ("APK 선택", "사용자 입력"),
        ("권한 찾기", "MobSF 정적 분석"),
        ("쉬운 말로 풀기", "정보 유형·설명"),
        ("두 앱 차이 보기", "공통·고유 권한"),
    ]
    boxes = [(20 + i * 455, 50, 345 + i * 455, 235) for i in range(4)]
    for i, (label, sub) in enumerate(labels):
        box = boxes[i]
        draw.rounded_rectangle(box, radius=18, outline="#5B6570", width=4, fill="#F7F8FA")
        cx = (box[0] + box[2]) / 2
        draw.text((cx, 107), label, fill="#17202A", font=font, anchor="mm")
        draw.text((cx, 176), sub, fill="#4B5563", font=small, anchor="mm")
        if i < 3:
            x1, x2 = box[2] + 8, boxes[i + 1][0] - 8
            cy = 143
            draw.line((x1, cy, x2, cy), fill="#4B5563", width=5)
            draw.polygon([(x2, cy), (x2 - 17, cy - 11), (x2 - 17, cy + 11)], fill="#4B5563")
    im.save(DIAGRAM, dpi=(200, 200))


def set_cell_margins(cell, top=110, start=150, bottom=110, end=150):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    mar = tcPr.first_child_found_in("w:tcMar")
    if mar is None:
        mar = OxmlElement("w:tcMar")
        tcPr.append(mar)
    for side, val in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = mar.find(qn("w:" + side))
        if node is None:
            node = OxmlElement("w:" + side)
            mar.append(node)
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")


def add_para(cell, text="", bold_lead=None, size=9.5, after=5, align=None):
    p = cell.add_paragraph()
    p.style = "Normal"
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.22
    p.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.LEFT
    if bold_lead and text.startswith(bold_lead):
        r = p.add_run(bold_lead)
        r.bold = True
        r2 = p.add_run(text[len(bold_lead):])
        runs = (r, r2)
    else:
        runs = (p.add_run(text),)
    for r in runs:
        r.font.name = "맑은 고딕"
        r.font.size = Pt(size)
        r.font.color.rgb = RGBColor(0, 0, 0)
    return p


def heading(cell, text, center=False):
    p = add_para(cell, text, size=11, after=7,
                 align=WD_ALIGN_PARAGRAPH.CENTER if center else None)
    for r in p.runs:
        r.bold = True
    return p


def clear_cell(cell):
    cell.text = ""
    cell.paragraphs[0]._element.getparent().remove(cell.paragraphs[0]._element)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_cell_margins(cell)


make_diagram()
doc = Document(SOURCE)
doc.core_properties.title = "DataMirror 일반 사용자를 위한 앱 권한 통역 도구 제안서"
doc.core_properties.subject = "오픈소스기초설계 프로젝트 제안서"

if "Title" not in doc.styles:
    title_style = doc.styles.add_style("Title", WD_STYLE_TYPE.PARAGRAPH)
else:
    title_style = doc.styles["Title"]
title_style.font.name = "맑은 고딕"
title_style.font.size = Pt(13)
title_style.font.bold = True
title_style.font.color.rgb = RGBColor(0, 0, 0)

for table in doc.tables:
    for row in table.rows:
        row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        for cell in row.cells:
            clear_cell(cell)

# Keep the main body and conclusion tables from breaking across pages.
for table in (doc.tables[3], doc.tables[4]):
    for row in table.rows:
        tr_pr = row._tr.get_or_add_trPr()
        if tr_pr.find(qn("w:cantSplit")) is None:
            tr_pr.append(OxmlElement("w:cantSplit"))

topic = doc.tables[0].cell(0, 0)
p = heading(topic, "1. 주제", center=True)
p = add_para(topic, "DataMirror 일반 사용자를 위한 앱 권한 통역 도구", size=12, after=12,
             align=WD_ALIGN_PARAGRAPH.CENTER)
p.style = "Title"
add_para(topic, "분반: __________    팀: __________    학번: __________    이름: __________",
         size=9, after=0, align=WD_ALIGN_PARAGRAPH.CENTER)

summary = doc.tables[1].cell(0, 0)
heading(summary, "2. 요약")
add_para(summary,
         "앱 권한명은 낯선 영어와 기술 용어가 많아 보험 약관처럼 읽기 어렵다. "
         "일반 사용자는 무엇을 허용하는지 모른 채 승인할 수 있고, 기술에 익숙한 사람도 권한의 의미를 꼼꼼히 확인해야 한다. "
         "DataMirror는 ‘정확한 위치 정보’ 권한을 ‘허용하면 이 앱이 내가 지금 어디 있는지 알 수 있어요’처럼 사용자의 말로 바꾼다. "
         "권한을 허용한 뒤 앱이 할 수 있는 일을 구체적으로 알려 준다. "
         "단, 선언만으로 실제 승인이나 데이터 사용은 알 수 없음을 명시한다.",
         size=9.1, after=0)

representative = doc.tables[1].cell(0, 1)
representative.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
heading(representative, "3. 대표 그림")
add_para(representative, "", after=0)

intro = doc.tables[2].cell(0, 0)
heading(intro, "4. 서론")
add_para(intro,
         "배경과 사례  Android 앱은 카메라·위치·연락처 등에 접근할 권한을 선언하고, 일부는 실행 중 승인을 요청한다 [1, 2]. "
         "ACCESS_FINE_LOCATION이라는 이름만으로는 뜻이 어렵다. ‘위치가 정확히 잡히면 이 앱은 내가 어느 건물에 있는지도 짐작할 수 있어요’처럼 설명하면 생활 속 의미가 드러난다.",
         bold_lead="배경과 사례  ")
add_para(intro,
         "문제 정의  사용자는 승인 전에 무엇을 허용하는지 이해하기 어렵다. 일반 사용자는 낯선 권한명을 넘기고 승인할 수 있으며, "
         "기술에 익숙한 사람도 목록만으로 앱이 그 권한을 왜 요구하는지 단정하기 어렵다. 두 앱의 차이를 찾기도 번거롭다.",
         bold_lead="문제 정의  ")
add_para(intro,
         "해결 방안  각 권한이 허용하는 접근 범위를 쉬운 말로 설명하고 원래 이름과 정보 유형을 함께 보여 준다. "
         "두 앱의 공통·고유 권한도 구분한다. 요청 이유나 실제 사용 여부는 추정하지 않는다.",
         bold_lead="해결 방안  ", after=0)

body = doc.tables[3].cell(0, 0)
heading(body, "5. 본론")
p = add_para(body, "", after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
p.add_run().add_picture(str(DIAGRAM), width=Cm(15.7))
add_para(body, "그림 1. 사용자를 위한 권한 통역과 비교 흐름", size=8.5, after=7,
         align=WD_ALIGN_PARAGRAPH.CENTER)
add_para(body,
         "시스템 개요  사용자가 APK를 올리면 선언된 권한을 사용자 관점 문장으로 보여 준다. "
         "CAMERA는 ‘허용하면 이 앱이 휴대폰 카메라로 사진이나 영상을 찍을 수 있어요’로 설명한다. "
         "MobSF 정적 분석 결과를 권한 설명과 연결한다 [3].",
         bold_lead="시스템 개요  ")
add_para(body,
         "핵심 요구사항  원래 권한명과 ‘허용하면 이 앱이…’ 문장을 함께 표시한다. "
         "설명이 없는 권한도 숨기지 않고, 권한 선언을 실제 데이터 사용으로 혼동하지 않도록 안내한다.",
         bold_lead="핵심 요구사항  ")
add_para(body,
         "필요 기술  MobSF 연동, 권한명과 한국어 설명을 연결하는 사전, 정보 유형별 목록과 비교 화면이 필요하다. "
         "현재 18개 권한 설명을 제공하며, 분석용 API 키는 서버에만 보관한다.",
         bold_lead="필요 기술  ")
add_para(body,
         "구현 및 개발 방향  현재 APK 분석 연동, 기본 설명, 앱 간 비교와 예시 화면을 구현했다. "
         "다음에는 설명을 사용자 관점 문장으로 고치고 실제 APK로 추출 정확도를 확인한다. "
         "사용자 평가에서 권한의 뜻을 이해하는지 측정하고 어려운 표현을 고친다.",
         bold_lead="구현 및 개발 방향  ", after=0)

conclusion = doc.tables[4].cell(0, 0)
heading(conclusion, "6. 결론")
add_para(conclusion,
         "DataMirror는 사용자가 권한의 뜻을 모른 채 승인하지 않도록, 앱이 요구하는 접근 범위를 쉬운 말로 알려 주는 권한 통역 도구다. "
         "권한 요청의 의미와 앱 간 차이를 읽기 쉽게 보여 주되, 권한 선언을 실제 데이터 사용으로 단정하지 않도록 돕는다.",
         after=5)
add_para(conclusion,
         "향후 실제 APK로 결과의 정확도를 확인하고 권한 설명을 보강하며, 사용자 평가로 설명의 이해도와 탐색 시간을 측정한다.",
         after=0)

for p in doc.paragraphs:
    if p.text.startswith("* 표지") or p.text.strip().startswith("* 7번"):
        p.text = ""
        p.paragraph_format.space_after = Pt(0)
    elif p.text == "7. 출처":
        p.clear()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run("7. 출처")
        r.bold = True
        r.font.name = "맑은 고딕"
        r.font.size = Pt(10.5)
    elif p.text.startswith("[1] 허균"):
        p.clear()
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run("[1] Android Developers, Permissions on Android, https://developer.android.com/guide/topics/permissions/overview")
        r.font.name = "맑은 고딕"
        r.font.size = Pt(8)
        p2 = doc.add_paragraph("[2] Android Developers, App manifest overview, https://developer.android.com/guide/topics/manifest/manifest-intro")
        p3 = doc.add_paragraph("[3] MobSF, Mobile Security Framework, https://github.com/MobSF/Mobile-Security-Framework-MobSF")
        for ref in (p2, p3):
            ref.paragraph_format.space_after = Pt(3)
            for run in ref.runs:
                run.font.name = "맑은 고딕"
                run.font.size = Pt(8)

for p in doc.paragraphs:
    if not p.text:
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1

doc.save(OUTPUT)
print(OUTPUT)
