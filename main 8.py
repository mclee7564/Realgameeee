from base64 import b64encode
from pathlib import Path

import streamlit as st


TITLE = "CASE 307 : 사라진 연구 기록"
APP_DIR = Path(__file__).resolve().parent
ASSETS = APP_DIR / "assets"
SUSPECTS = (
    dict(id="doyoon", name="김도윤", age=24, items=("검은색 볼펜", "라이터"),
         profile="연구 보조원 · 검은 앞머리와 흰 실험복", statement="보관함 옆 세척대의 물때를 닦았다"),
    dict(id="seoyeon", name="이서연", age=27, items=("파란색 볼펜", "온도계"),
         profile="실험 담당 연구원 · 묶은 머리와 흰 실험복", statement="실험을 마치고 실험대 A를 닦았다"),
    dict(id="minjun", name="박민준", age=31, items=("검은색 볼펜", "자석"),
         profile="장비 관리 담당자 · 사각 안경과 남색 작업복", statement="장비 선반을 정리하고 마른 천으로 닦았다"),
    dict(id="grandpa", name="최영식", age=68, items=("지팡이", "검은색 볼펜", "작은 손전등"),
         profile="연구소 전직 관리 담당자 · 흰머리와 안경", statement="사건 당일 연구소 근처에 있었다"),
)
CLUES = {1: "번진 메모지", 2: "숫자가 적힌 메모", 3: "길어진 금속 막대", 4: "보관함 앞의 마른 얼룩"}
CLEANUP_LOG = (
    ("17:10", "이서연", "실험대 A", "중성 세정제로 실험대 닦음"),
    ("17:25", "박민준", "장비 선반", "마른 천으로 선반과 장비 외부 닦음"),
    ("17:40", "김도윤", "보관함 옆 세척대", "구연산 물때 제거제로 세척대 물때 제거"),
    ("17:50", "최영식", "연구소 외부 출입구", "구연산 물때 제거제로 출입구 타일 닦음"),
)
PH_SWATCHES = ("#bd3c52", "#cc493e", "#d45332", "#e27735", "#e6a340", "#dfbd55", "#b1bb55", "#6ba45d", "#4b9a75", "#419487", "#478ba2", "#547cb2", "#666db0", "#7b61ac", "#8e58a1")
STAIN_CHECKS = ("ph_checked", "cleanup_checked")

st.set_page_config(page_title=TITLE, page_icon="🔎", layout="wide", initial_sidebar_state="collapsed")


def asset(filename):
    for directory in (ASSETS, APP_DIR):
        try:
            image = (directory / filename).read_bytes()
        except OSError:
            continue
        if len(image) >= 24 and image.startswith(b"\x89PNG\r\n\x1a\n"):
            return (
                "data:image/png;base64," + b64encode(image).decode("ascii"),
                int.from_bytes(image[16:20], "big"), int.from_bytes(image[20:24], "big"),
            )
    return None


def picture(filename, alt, cls):
    art = asset(filename)
    if art:
        source, width, height = art
        return f'<img src="{source}" alt="{alt}" class="{cls}" width="{width}" height="{height}">'
    return f'<div class="{cls} image-missing" role="img" aria-label="{alt} 이미지 없음">이미지 없음</div>'


def scene_art(filename, target):
    art = asset(filename)
    if art:
        st.html(f'<style>.st-key-{target} {{ --scene-art: url("{art[0]}"); }}</style>')


def go(page):
    st.session_state.page = page
    st.session_state.panel = None


def reset():
    for key, value in dict(page="intro", panel=None, clues=set(), solved=False, tried=False, verdict=None, ph_checked=False, cleanup_checked=False, stain_view=None).items():
        st.session_state[key] = value
    st.session_state.pop("answer", None)


def open_panel(panel, inline=False):
    st.session_state.panel = panel
    st.session_state.inline_panel = inline
    if panel in CLUES and panel != 4:
        st.session_state.clues = st.session_state.clues | {panel}


def inspect_stain(key):
    st.session_state.stain_view = key
    st.session_state[key] = True


def close_panel():
    st.session_state.panel = None


def panel_button(label, key, panel, **options):
    # The browser chooses the visible button, including on tablets using a desktop user agent.
    for mode in ("popup", "inline"):
        st.button(label, key=f"{mode}_{key}", on_click=open_panel,
                  args=(panel, mode == "inline"), **options)


def submit_answer():
    answer = st.session_state.answer.strip()
    st.session_state.tried = True
    st.session_state.solved = answer.isdecimal() and int(answer) == 24


def accuse(suspect):
    if len(st.session_state.clues) == len(CLUES):
        st.session_state.verdict = suspect
        go("result")


def header(label, title, description=""):
    caption = f'<p class="description">{description}</p>' if description else ""
    st.html(f'<header class="page-heading"><p class="kicker">{label}</p><h1>{title}</h1>{caption}</header>')


def dossier(index, s, heading, *, show_profile=True):
    portrait = picture(f'suspect_{s["id"]}.png', f'{s["name"]} 픽셀 초상', 'portrait')
    items = ''.join(f'<li>{item}</li>' for item in s['items'])
    profile = f'<p class="profile">{s["profile"]}</p>' if show_profile and s.get('profile') else ''
    statement = f'<p class="statement"><strong>진술</strong> “{s["statement"]}”</p>' if show_profile and s.get('statement') else ''
    return f'''
        <article class="dossier">
            <div class="portrait-frame"><span aria-hidden="true">{index:02}</span>{portrait}</div>
            <div class="person"><{heading}>{s['name']}</{heading}><p class="age">{s['age']}세</p>
                {profile}<ul aria-label="소지품">{items}</ul>{statement}
            </div>
        </article>'''


def dossiers(compact=False, heading="h2"):
    cards = ''.join(dossier(index, s, heading) for index, s in enumerate(SUSPECTS, 1))
    st.html(f'<div class="dossiers{" compact" if compact else ""}">{cards}</div>')


def ink_panel():
    captions = ''.join(f'<span>{name}</span>' for name in ("현장 메모", *(s['name'] for s in SUSPECTS)))
    st.html(f'''
        <p>현장 메모 한 장과 네 용의자의 볼펜을 같은 종이, 같은 용매, 같은 시간 조건에서 비교했어요.</p>
        <figure class="ink">
            {picture('ink_comparison.png', '현장 메모와 네 용의자의 잉크 시료를 나란히 놓은 사진', 'ink-sheet')}
            <figcaption>{captions}</figcaption>
        </figure>
        <p class="science"><strong>잉크의 성질과 용해도</strong><br>잉크의 성분이 용매에 녹는 정도는 서로 다를 수 있어요.</p>''')


def number_panel():
    st.html('''<div class="problem"><span class="kicker">현장 메모</span>
        <p>운반 로봇이 일정한 속력으로 6초 동안 144m를 이동했어요. 로봇의 속력은 몇 m/s일까요?</p></div>''')
    solved = st.session_state.solved
    with st.form("number-check", border=False):
        st.text_input("정답 숫자", key="answer", max_chars=8, disabled=solved)
        st.form_submit_button("정답 확인", type="primary", on_click=submit_answer, disabled=solved)
    if solved:
        st.html('<output class="answer-code" aria-live="polite">24</output>')
    elif st.session_state.tried:
        st.html('<p class="error-note" role="status">정답이 아니에요. 숫자를 다시 입력해 주세요.</p>')


def expansion_panel():
    st.html(f'''
        <div class="storage-view">{picture('background_storage.png', '금속 막대가 발견된 보관실', 'storage-image')}</div>
        <p>보관함 앞 작업대에서 금속 막대를 찾았어요. 한쪽 끝을 평소 위치에 맞추자, 반대쪽 끝이 작업대의 기준 표시를 조금 넘어 있었어요.</p>
        <div class="rod-chart" role="img" aria-label="길이 비교: 발견 직후 막대가 평소보다 길어요. 차이를 확대해 그렸어요.">
            <div><span>평소 길이</span><i></i></div><div><span>발견 직후</span><i></i></div>
        </div>
        <p class="science"><strong>열팽창</strong><br>금속은 온도가 올라가면 길이가 조금 늘어나요. 막대 길이만으로는 무엇이 데웠는지, 누가 가까이 있었는지 알 수 없어요.</p>''')


def notebook_panel(*, inline=False):
    dossiers(compact=True, heading="h2" if inline else "h3")


def ph_comparison():
    swatches = ''.join(f'<i style="--swatch:{color}"></i>' for color in PH_SWATCHES)
    field = picture('ph_strip_stain.png', '황주황색으로 변한 현장 얼룩 시료 시험지', 'ph-art')
    cleaner = picture('ph_strip_cleaner.png', '주황색으로 변한 물때 제거제 시료 시험지', 'ph-art')
    label = picture('citric_cleaner_label.png', '공용 구연산 세정제 라벨', 'ph-art')
    st.html(f'''
        <div class="ph-grid" aria-label="pH 시험지 비교 결과">
            <figure>{field}<figcaption>현장 얼룩 시료 <small>약 pH 4 · 산성</small></figcaption></figure>
            <figure>{cleaner}<figcaption>세정제 시료 <small>약 pH 3 · 산성</small></figcaption></figure>
            <figure><div class="ph-scale" role="img" aria-label="pH 0에서 6까지 산성, 7 중성, 8에서 14까지 염기성">
                <div aria-hidden="true" class="ph-colors">{swatches}</div>
                <div aria-hidden="true" class="ph-ticks"><span>0</span><span>7</span><span>14</span></div>
                <div aria-hidden="true" class="ph-ranges"><span>산성</span><span>중성</span><span>염기성</span></div>
            </div><figcaption>pH 색상표</figcaption></figure>
            <figure>{label}<figcaption>구연산 물때 제거제 <small>연구실 공용 물품</small></figcaption></figure>
        </div>''')


def cleanup_table():
    rows = ''.join('<tr>' + ''.join(f'<td>{value}</td>' for value in row) + '</tr>' for row in CLEANUP_LOG)
    st.html(f'''<table class="cleanup-log"><caption>연구실 청소 기록</caption>
        <thead><tr><th scope="col">시간</th><th scope="col">담당자</th><th scope="col">작업 구역</th><th scope="col">작업 내용</th></tr></thead>
        <tbody>{rows}</tbody></table>''')


def stain_panel():
    st.html('<p>보관함 앞 바닥에 마른 얼룩이 남아 있어요. 물에 녹인 얼룩 시료와 세척대에 비치된 공용 물때 제거제 시료를 시험지로 각각 살펴볼 수 있어요.</p>')
    active = st.session_state.get("stain_view")
    with st.container(key="stain_actions"):
        st.button("pH 시험지로 비교", key="compare_ph", type="primary" if active == "ph_checked" else "secondary",
                  on_click=inspect_stain, args=("ph_checked",))
        st.button("청소 기록 보기", key="show_cleanup", type="primary" if active == "cleanup_checked" else "secondary",
                  on_click=inspect_stain, args=("cleanup_checked",))
    checked = sum(st.session_state[key] for key in STAIN_CHECKS)
    if checked == len(STAIN_CHECKS) and 4 not in st.session_state.clues:
        st.session_state.clues = st.session_state.clues | {4}
        if not st.session_state.get("inline_panel", False):
            st.rerun()  # Refresh progress behind the desktop popup as well.
    status = "조사 완료" if checked == len(STAIN_CHECKS) else f"확인 항목 {checked} / {len(STAIN_CHECKS)}"
    st.html(f'<p class="stain-status" role="status">{status}</p>')
    if active == "ph_checked":
        ph_comparison()
    elif active == "cleanup_checked":
        cleanup_table()


def pick_suspect(suspect):
    if st.button(f'{suspect["name"]} 선택', key=f'pick_{suspect["id"]}', width="stretch"):
        accuse(suspect['id'])
        st.rerun()


def accusation_panel(*, inline=False):
    prompt = '<p>네 증거를 함께 고려해 한 명을 선택해 주세요. 라이터 같은 소지품 하나만으로는 범인을 단정할 수 없어요.</p>'
    if inline:
        with st.container(key="quick_picks"):
            for suspect in SUSPECTS:
                pick_suspect(suspect)
        st.html(prompt)
        cards = ''.join(dossier(i, s, 'h2', show_profile=False) for i, s in enumerate(SUSPECTS, 1))
        st.html(f'<div class="dossiers compact">{cards}</div>')
        return
    st.html(prompt)
    with st.container(key="lineup"):
        for index, s in enumerate(SUSPECTS, 1):
            with st.container(key=f'lineup_{s["id"]}'):
                st.html(f'<div class="compact">{dossier(index, s, "h3", show_profile=False)}</div>')
                pick_suspect(s)


PANELS = {
    1: (f"증거 1: {CLUES[1]}", ink_panel),
    2: (f"증거 2: {CLUES[2]}", number_panel),
    3: (f"증거 3: {CLUES[3]}", expansion_panel),
    4: (f"증거 4: {CLUES[4]}", stain_panel),
    "notebook": ("수사 메모", notebook_panel),
    "accusation": ("최종 추리", accusation_panel),
}
POPUPS = {key: st.dialog(title, width="small" if key == 2 else "medium", on_dismiss=close_panel)(render)
          for key, (title, render) in PANELS.items()}


def inline_panel(panel):
    title, render = PANELS[panel]
    with st.container(key="case_panel"):
        st.button("← 조사 화면으로 돌아가기", key="back_to_lab", on_click=close_panel)
        st.html(f'<header class="case-panel-heading"><h1>{title}</h1></header>')
        if panel in ("accusation", "notebook"):
            render(inline=True)
        else:
            render()


def intro():
    scene_art("background_start.png", "intro")
    with st.container(key="intro"):
        with st.container(key="title_card"):
            st.html('''<div class="title-face">
                <span class="title-mark" aria-hidden="true"></span>
                <p class="kicker">307호 · 야간 수사</p>
                <h1><span translate="no">CASE 307 :</span> 사라진 연구 기록</h1>
            </div>''')
            st.button("게임 시작", type="primary", on_click=go, args=("briefing",))


def briefing():
    with st.container(key="report"):
        header("사건 파일 / 307", "사라진 연구 기록", "18:00에 연구소 307호의 연구 기록이 사라진 사실을 확인했어요. 실제로 사라진 시각은 아직 알 수 없어요.<br>현장 조사를 시작하기 전에 용의자의 정보를 확인해 주세요.")
        dossiers()
        st.button("추리 시작", type="primary", on_click=go, args=("lab",))


def lab():
    panel = st.session_state.panel
    if panel in PANELS and st.session_state.get("inline_panel", False):
        inline_panel(panel)
        return
    count = len(st.session_state.clues)
    scene_art("background_lab.png", "lab_scene")
    with st.container(key="lab"):
        with st.container(key="lab_header"):
            st.html('''<header><p class="kicker">CASE 307 / 현장 조사</p><h1>307호 연구실</h1></header>''')
            panel_button("수사 메모", "notebook", "notebook")
        with st.container(key="lab_scene"):
            st.html('<div class="scene-stamp" aria-hidden="true">◉　307호 · 현장 확보</div>')
            with st.container(key="hotspots"):
                for n, name in CLUES.items():
                    marker = "✓" if n in st.session_state.clues else f"0{n}"
                    panel_button(f"{marker}　{name}", f"clue_{n}", n, width="stretch")
        with st.container(key="lab_footer"):
            pips = "".join(f'<i class="{"filled" if n in st.session_state.clues else ""}"></i>' for n in CLUES)
            hint = "모든 증거를 조사하면 열려요." if count < len(CLUES) else "모든 증거를 조사했어요."
            st.html(f'<div role="status"><div class="progress-status"><span class="kicker">증거 조사</span><span class="pips" aria-hidden="true">{pips}</span><strong>{count} / {len(CLUES)}</strong></div><small class="progress-hint">{hint}</small></div>')
            panel_button("범인 추리하기", "accusation", "accusation", type="primary", disabled=count != len(CLUES))

    if panel in POPUPS:
        POPUPS[panel]()


def result():
    success = st.session_state.verdict == "doyoon"
    with st.container(key="report"):
        if success:
            header("사건 파일 / 307", "수사 성공", "네 가지 증거를 함께 검토해 김도윤의 소행임을 밝혀냈어요.")
            st.html('''<ol class="findings">
                <li><strong>01 · 잉크 시료</strong><p>김도윤과 최영식의 시료 모두 현장 메모와 비슷하게 번졌어요. 다만 번진 끝 위에 작은 점이 따로 찍힌 무늬는 현장 메모와 김도윤의 시료에서 공통으로 보였어요.</p></li>
                <li><strong>02 · 계산 결과</strong><p>메모에서 구한 수 24는 김도윤의 나이인 24세와 일치했어요. 최영식은 68세예요.</p></li>
                <li><strong>03 · 열팽창</strong><p>길어진 금속 막대는 열을 받은 정황이고, 김도윤의 라이터는 가능한 열원이었어요. 라이터만으로 단정하지 않고 다른 단서와 함께 판단했어요.</p></li>
                <li><strong>04 · 마른 얼룩과 청소 기록</strong><p>현장 얼룩과 구연산 세정제는 둘 다 산성이었어요. 18:00에 기록이 없어진 사실이 확인되기 전, 김도윤은 보관함 옆 세척대에서, 최영식은 연구소 외부 출입구에서 같은 공용 세정제를 사용했어요. pH만으로는 얼룩의 성분이나 누가 흘렸는지 알 수 없어요. 청소 기록은 두 사람이 어디에서 작업했는지 보여 주는 보조 단서예요.</p></li>
            </ol>''')
            st.button("처음부터 다시 하기", type="primary", on_click=reset)
        else:
            chosen = next(s['name'] for s in SUSPECTS if s['id'] == st.session_state.verdict)
            header("사건 파일 / 307", "수사 실패", f"{chosen}에 대한 추리가 네 증거와 모두 맞아떨어지지 않았어요.")
            st.button("다시 조사하기", type="primary", on_click=go, args=("lab",))


CSS = ':root {\n  color-scheme: dark;\n  --night: #080c18;\n  --panel: #111a2d;\n  --line: #465979;\n  --ink: #f0f4ff;\n  --muted: #b7c5dc;\n  --mint: #a0efd9;\n  --font: Pretendard, -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Malgun Gothic", "Noto Sans KR", system-ui, sans-serif;\n  --mono: ui-monospace, "Cascadia Mono", Consolas, monospace;\n}\n[data-testid="stAppViewContainer"], [data-testid="stMain"] { background: var(--night); color: var(--ink); }\n[data-testid="stAppViewContainer"] :is(h1, h2, h3, p, button, label, input, li, figcaption),\n[data-testid="stDialog"] :is(h1, h2, h3, p, button, label, input, li, figcaption) {\n  font-family: var(--font); word-break: keep-all;\n}\n[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer,\n[data-testid="stHeadingWithActionElements"] a { display: none !important; }\nhtml:has(.st-key-lab), body:has(.st-key-lab), [data-testid="stAppViewContainer"]:has(.st-key-lab), [data-testid="stMain"]:has(.st-key-lab) { overflow: hidden; }\n[data-testid="stMainBlockContainer"] { max-width: 1260px; padding: clamp(10px, 2.2vh, 24px) clamp(10px, 2.6vw, 34px); }\n[data-testid="stMainBlockContainer"]:has(.st-key-intro) { max-width: none; padding: 0; }\n:is(.title-face, .page-heading, .st-key-lab_header) h1 { margin: 0; text-wrap: balance; }\n.kicker { color: var(--mint); font-family: var(--mono) !important; font-size: .78rem; font-weight: 700; letter-spacing: .11em; margin: 0; }\n:is(.st-key-report, .st-key-lab, .st-key-intro, .st-key-case_panel, [data-testid="stDialog"]) button:not([aria-label="Close"]) {\n  border: 1px solid #677d9f; border-radius: 0; color: var(--ink); background: #1c2a43;\n  box-shadow: 3px 3px 0 #070c18; min-height: 44px; padding: .45rem .95rem; font-weight: 750; touch-action: manipulation;\n}\n:is(.st-key-report, .st-key-lab, .st-key-intro, .st-key-case_panel, [data-testid="stDialog"]) button:hover:not(:disabled):not([aria-label="Close"]) { background: #2c415e; border-color: var(--mint); color: white; }\n:is(.st-key-report, .st-key-lab, .st-key-intro, .st-key-case_panel, [data-testid="stDialog"]) button:is([kind="primary"], [data-testid$="Primary"]):not(:disabled) { background: var(--mint); border-color: var(--mint); color: #0d2030; }\n:is(.st-key-report, .st-key-lab, .st-key-intro, .st-key-case_panel, [data-testid="stDialog"]) button:is([kind="primary"], [data-testid$="Primary"]):hover:not(:disabled) { background: #c1ffed; color: #0d2030; }\n:is(.st-key-report, .st-key-lab, .st-key-intro, .st-key-case_panel, [data-testid="stDialog"]) button p { font-size: .88rem; font-weight: 760; line-height: 1.3; }\n:is(.st-key-lab, .st-key-case_panel, [data-testid="stDialog"]) button:disabled { opacity: 1; color: #b2bdd0; background: #222c3f; border-color: #506078; cursor: not-allowed; }\n:is(button, input):focus-visible { outline: 2px solid #ffde90 !important; outline-offset: 3px; }\n\n.st-key-intro {\n  min-height: 100dvh; display: flex; flex-direction: column; align-items: center; justify-content: center;\n  padding: 24px; background-color: #111a32;\n  background-image: radial-gradient(ellipse at 50% 37%, #10172a13 0%, #0a102395 55%, #060914f5 100%), var(--scene-art, none);\n  background-size: cover; background-position: center 53%; image-rendering: pixelated;\n}\n.st-key-title_card {\n  width: min(100%, 605px) !important; margin-inline: auto; flex: 0 0 auto; align-items: center; gap: 24px;\n  padding: clamp(27px, 5vw, 58px) clamp(10px, 5vw, 40px); background: #080e20e8;\n  border: 1px solid #8290b2; outline: 1px solid #394967; outline-offset: 5px;\n  box-shadow: 9px 10px 0 #080e20, inset 0 0 0 5px #131e35;\n}\n.st-key-title_card > [data-testid="stElementContainer"]:has(button) { width: auto !important; }\n.st-key-title_card button { min-width: 185px; }\n.title-face { text-align: center; color: var(--ink); }\n.title-mark { display: block; margin: 0 auto 21px; width: 15px; height: 15px; background: var(--mint); box-shadow: 0 0 22px #a0efd977; clip-path: polygon(0 33%,33% 33%,33% 0,66% 0,66% 33%,100% 33%,100% 66%,66% 66%,66% 100%,33% 100%,33% 66%,0 66%); }\n.title-face h1 { color: var(--ink); font-size: clamp(1.38rem, 4.4vw, 2.65rem); letter-spacing: -.025em; line-height: 1.16; padding: .35rem 0 0; }\n.title-face h1 span { display: block; font: 900 clamp(2.18rem, 8vw, 5.15rem)/1.13 var(--mono); letter-spacing: -.075em; color: var(--ink); margin-bottom: .45rem; text-shadow: 4px 4px 0 #3a567c; }\n\n.st-key-report { padding: clamp(15px, 3vw, 35px); background: var(--panel); border: 1px solid var(--line); gap: clamp(.7rem, 2vh, 1.4rem); }\n.st-key-report:has(.dossiers) { padding: clamp(12px, 2vw, 26px); }\n.page-heading { border-bottom: 1px solid var(--line); padding: 0 0 .75rem; }\n.page-heading h1, .st-key-lab_header h1 { color: var(--ink); letter-spacing: -.02em; font-size: clamp(1.45rem, 3vw, 2.65rem); padding: .1em 0; }\n.description { color: var(--muted); margin: .25rem 0 0; line-height: 1.7; }\n.dossiers, .st-key-lineup { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: clamp(7px, 1.3vw, 18px); }\n.dossier { min-width: 0; border: 1px solid var(--line); background: #10192b; }\n.portrait-frame { background: #1b2031; position: relative; }\n.portrait-frame span { position: absolute; left: 8px; top: 7px; font: bold .78rem var(--mono); color: var(--mint); z-index: 1; }\n.portrait { display: block; width: 100%; height: clamp(96px, 23vh, 220px); object-fit: contain; image-rendering: pixelated; }\n.person { padding: .58rem clamp(5px, 1.35vw, 16px) .7rem; }\n.person :is(h2,h3) { margin: 0; padding: 0; color: var(--ink); font-size: clamp(.95rem, 2.3vw, 1.35rem); }\n.person .age { color: var(--muted); margin: .15rem 0 .35rem; }\n.person ul { margin: 0; padding: 0; list-style: none; font-size: clamp(.75rem, 1.6vw, .9rem); color: var(--ink); }\n.person li + li { margin-top: .16rem; }\n.person .profile, .person .statement { color: var(--muted); font-size: clamp(.73rem, 1.55vw, .85rem); line-height: 1.5; margin: .35rem 0; }\n.person .statement { padding-top: .35rem; border-top: 1px solid var(--line); }\n.person .statement strong { color: var(--ink); }\n.compact .portrait { height: clamp(70px, 17vh, 145px); }\n.st-key-lineup > [data-testid="stLayoutWrapper"] { min-width: 0; }\n.st-key-lineup [class*="st-key-lineup_"] { height: 100%; justify-content: space-between; gap: .45rem; }\n.st-key-lineup [class*="st-key-lineup_"] > [data-testid="stElementContainer"]:first-child { flex: 1; }\n.st-key-lineup :is(.stHtml, .compact, .dossier) { height: 100%; }\n.st-key-lineup .person li { line-height: 1.4; }\n.st-key-lineup .person ul { min-height: 4.65em; }\n.image-missing { display: grid; place-items: center; padding: .4rem; text-align: center; color: var(--muted); background: #1b243b; }\n\n.st-key-lab { --lab-height: min(850px, calc(100dvh - clamp(20px, 4.4vh, 48px))); height: var(--lab-height) !important; min-height: var(--lab-height); flex: none; gap: 0; border: 1px solid var(--line); background: var(--panel); }\n.st-key-lab > [data-testid="stLayoutWrapper"] { width: 100%; flex: 0 0 auto; }\n.st-key-lab > [data-testid="stLayoutWrapper"]:has(> .st-key-lab_scene) { flex: 1 1 0; min-height: 0; }\n.st-key-lab_header, .st-key-lab_footer { flex: 0 0 auto; display: flex; flex-direction: row; align-items: center; justify-content: space-between; gap: .45rem; padding: clamp(7px, 1.4vh, 16px) clamp(8px, 1.8vw, 23px); }\n.st-key-lab_header > [data-testid="stElementContainer"], .st-key-lab_footer > [data-testid="stElementContainer"] { width: auto !important; }\n.st-key-lab_header h1 { font-size: clamp(1.15rem, 2.8vw, 2rem); }\n.st-key-lab_header .kicker { margin: 0; }\n.st-key-lab_scene {\n  min-height: 0; flex: 1 1 0; position: relative; border-block: 1px solid var(--line);\n  background-color: #202c47;\n  background-image: linear-gradient(180deg, #10162960, transparent 30%, #090e1b15 52%, #090e1ba8 100%), var(--scene-art, none), linear-gradient(#11182fcf, #10172edf), var(--scene-art, none);\n  background-size: cover, contain, cover, cover; background-position: center; background-repeat: no-repeat; image-rendering: pixelated;\n}\n.scene-stamp { width: max-content; margin: 12px; padding: 5px 9px; background: #0a1223e8; color: var(--mint); border: 1px solid var(--line); font: 700 clamp(.65rem, 1.2vw, .75rem) var(--mono); }\n.st-key-hotspots { position: absolute; bottom: clamp(10px, 11%, 85px); left: 50%; transform: translateX(-50%); display: grid; grid-template-columns: repeat(4,minmax(0,1fr)); gap: clamp(6px, 1.25vw, 16px); width: min(95%, 960px) !important; }\n.st-key-hotspots > [data-testid="stElementContainer"] { min-width: 0; }\n.st-key-hotspots button:not(:disabled) { min-height: clamp(46px, 6.5vh, 58px); padding: .35rem .3rem; border-color: #819bc2; background: #122038; }\n.st-key-hotspots button p { font-size: clamp(.69rem, 1.45vw, 1rem); }\n.progress-status { display: flex; align-items: center; flex-wrap: wrap; gap: clamp(.23rem, 1vw, .85rem); color: var(--ink); }\n.progress-status .kicker { letter-spacing: 0; }\n.progress-hint { display: block; color: var(--muted); font-size: .75rem; margin-top: .2rem; word-break: keep-all; }\n.pips { display: inline-flex; gap: 4px; }\n.pips i { display: block; width: clamp(6px, 1.3vw, 13px); height: 9px; background: #283652; border: 1px solid #627699; }\n.pips i.filled { background: var(--mint); border-color: var(--mint); }\n.progress-status strong { font: 800 .84rem var(--mono); }\n\n/* Small and touch screens open a normal page rather than a native dialog. */\n.st-key-lab [class*="st-key-inline_"] { display: none; }\n@media (pointer: coarse), (max-width: 700px) {\n  .st-key-lab [class*="st-key-inline_"] { display: block; }\n  .st-key-lab [class*="st-key-popup_"] { display: none; }\n}\n[data-testid="stMain"]:has(.st-key-case_panel) { scroll-padding-top: calc(68px + env(safe-area-inset-top, 0px)); }\n[data-testid="stMainBlockContainer"]:has(.st-key-case_panel) {\n  max-width: 780px;\n  padding: max(0px, env(safe-area-inset-top, 0px)) max(10px, env(safe-area-inset-right, 0px))\n    max(22px, env(safe-area-inset-bottom, 0px)) max(10px, env(safe-area-inset-left, 0px));\n}\n.st-key-case_panel { padding: 0 clamp(10px, 3vw, 22px) 16px; gap: .7rem; background: var(--panel); border: 1px solid var(--line); }\n.st-key-case_panel > .st-key-back_to_lab {\n  position: sticky; top: env(safe-area-inset-top, 0px); z-index: 2; width: 100% !important;\n  padding-block: 8px; border-bottom: 1px solid var(--line); background: var(--panel);\n}\n.case-panel-heading h1 { margin: 0; padding: 0; color: var(--ink); font-size: clamp(1.2rem, 4.5vw, 1.75rem); text-wrap: balance; }\n.st-key-case_panel p { color: var(--ink); line-height: 1.7; }\n.st-key-case_panel .kicker { color: var(--mint); }\n.st-key-case_panel .person :is(.age, .profile, .statement) { color: var(--muted); }\n.st-key-quick_picks { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: .55rem; }\n.st-key-quick_picks > [data-testid="stElementContainer"] { min-width: 0; }\n.st-key-quick_picks button:not(:disabled) { border-color: var(--mint); color: var(--mint); }\n\n[data-testid="stDialog"] [role="dialog"] {\n  /* Keep the native dialog\'s width; narrowing only its styled surface can leave a white strip. */\n  --dialog-surface: #101829;\n  position: relative !important;\n  display: flex; flex-direction: column;\n  box-sizing: border-box;\n  max-height: calc(100dvh - 60px); overflow: hidden; isolation: isolate;\n  transform: none !important; transition: none !important;\n  background: var(--dialog-surface) !important; border: 1px solid #7186a9; border-radius: 0 !important;\n  color: var(--ink); box-shadow: 8px 8px 0 #080d19;\n}\n[data-testid="stDialog"] [role="dialog"] > div {\n  box-sizing: border-box; width: 100%; min-width: 0; background: var(--dialog-surface);\n}\n[data-testid="stDialog"] [role="dialog"] > div:first-child { flex: 0 0 auto; padding-inline-end: 65px !important; }\n[data-testid="stDialog"] [role="dialog"] > div:nth-child(2) {\n  flex: 1 1 auto; min-height: 0; overflow-x: hidden; overflow-y: auto;\n  overscroll-behavior-y: contain; touch-action: pan-y pinch-zoom;\n  -webkit-overflow-scrolling: touch; scrollbar-color: #627699 #101829;\n}\n[data-testid="stDialog"] h2 { font-size: clamp(1.12rem, 2.6vw, 1.52rem); color: var(--ink); }\n[data-testid="stDialog"] button[aria-label="Close"] { position: absolute; z-index: 1; top: 22px; right: 23px; color: var(--ink); border-radius: 0; border: 1px solid #687c9e; background: #242f47; width: 36px; height: 36px; }\n[data-testid="stDialog"] p { color: var(--ink); line-height: 1.65; }\n:is(.st-key-case_panel, [data-testid="stDialog"]) input { background: #1b2940; color: var(--ink); font-size: 1rem; }\n:is(.st-key-case_panel, [data-testid="stDialog"]) label p { color: var(--ink); }\n.ink { margin: .7rem 0; }\n.ink-sheet { display: block; width: 100%; height: auto; image-rendering: pixelated; border: 1px solid var(--line); }\n.ink-sheet.image-missing { min-height: 75px; }\n.ink figcaption { display: grid; grid-template-columns: repeat(5,minmax(0,1fr)); gap: 4px; padding: .45rem 0; text-align: center; color: var(--ink); font-size: clamp(.72rem, 1.8vw, .9rem); }\n.science, .problem { padding: .55rem .8rem; border-left: 3px solid var(--mint); background: #1a2840; }\n.science strong { color: var(--mint); }\n.problem p { margin: .35rem 0; }\n.answer-code { display: block; padding: .5rem .8rem; border: 1px solid var(--line); color: var(--mint); font: bold 2.45rem var(--mono); }\n:is(.st-key-case_panel, [data-testid="stDialog"]) .error-note { color: #ffc0bb; }\n.storage-image { display: block; width: 100%; height: clamp(92px, 23vh, 196px); object-fit: cover; object-position: center 45%; image-rendering: pixelated; }\n.rod-chart { padding: .4rem 0; }\n.rod-chart div { display: grid; align-items: center; grid-template-columns: 6.2rem 1fr; gap: .3rem; padding: .2rem 0; font-size: .82rem; color: var(--muted); }\n.rod-chart i { width: 72%; height: 10px; background: #6b829e; border-top: 3px solid #b4c6d5; }\n.rod-chart div:nth-child(2) i { width: 83%; background: #b98551; border-color: #f7cb98; }\n.st-key-stain_actions { display: flex; flex-direction: row; flex-wrap: wrap; gap: .5rem; }\n.st-key-stain_actions > [data-testid="stElementContainer"] { width: auto !important; }\n.st-key-stain_actions button p { color: inherit; }\n:is(.st-key-case_panel, [data-testid="stDialog"]) .stain-status { margin: 0; color: var(--mint); font-size: .85rem; font-weight: 700; }\n.ph-grid { display: grid; grid-template-columns: 1fr 1fr 1.35fr 1.15fr; gap: clamp(5px, 1.2vw, 12px); }\n.ph-grid figure { margin: 0; min-width: 0; border: 1px solid var(--line); padding: .4rem; background: #19253c; }\n.ph-art { display: block; width: 100%; height: auto; aspect-ratio: 128 / 72; object-fit: contain; image-rendering: pixelated; background: #10192b; }\n.ph-grid figcaption { margin-top: .35rem; color: var(--ink); font-size: .83rem; line-height: 1.4; }\n.ph-grid small { display: block; margin-top: .15rem; color: var(--muted); font-size: .75rem; font-variant-numeric: tabular-nums; }\n.ph-scale { min-height: 70px; display: flex; flex-direction: column; justify-content: center; padding-block: .25rem; }\n.ph-colors { display: grid; grid-template-columns: repeat(15, 1fr); }\n.ph-colors i { height: 17px; background: var(--swatch); }\n.ph-ticks, .ph-ranges { display: flex; justify-content: space-between; color: var(--ink); gap: 2px; }\n.ph-ticks { font: .72rem var(--mono); padding-top: .24rem; }\n.ph-ranges { font-size: .66rem; color: var(--muted); }\n.cleanup-log { width: 100%; border-collapse: collapse; color: var(--ink); font-size: clamp(.76rem, 1.7vw, .9rem); line-height: 1.5; word-break: keep-all; }\n.cleanup-log caption { text-align: left; color: var(--ink); font-weight: 700; margin-bottom: .35rem; }\n.cleanup-log :is(th,td) { padding: .35rem clamp(.25rem, 1.1vw, .65rem); text-align: left; border: 1px solid var(--line); }\n.cleanup-log th { background: #263655; }\n.cleanup-log td { background: #172239; }\n.cleanup-log :is(th,td):first-child { white-space: nowrap; font-variant-numeric: tabular-nums; }\n@media (max-width: 540px) {\n  .dossiers, .st-key-lineup { grid-template-columns: repeat(2,minmax(0,1fr)); }\n  .st-key-lineup .portrait { height: 88px; }\n  .st-key-hotspots { grid-template-columns: repeat(2, minmax(0,1fr)); bottom: clamp(8px, 7%, 45px); }\n  .ph-grid { grid-template-columns: repeat(2, minmax(0,1fr)); }\n  .st-key-case_panel .dossiers:has(.statement) { grid-template-columns: minmax(0,1fr); }\n  .st-key-case_panel .cleanup-log td { overflow-wrap: anywhere; }\n  [data-testid="stDialog"] [role="dialog"] > div:first-child [data-testid="stMarkdownContainer"] > p { font-size: 1.2rem; }\n}\n@media (pointer: coarse), (max-width: 600px) {\n  [data-testid="stDialog"] > div:has(> [role="dialog"]) { padding-block: 0 !important; }\n  [data-testid="stDialog"] [role="dialog"] {\n    --dialog-viewport: 100vh;\n    --dialog-top: max(12px, env(safe-area-inset-top, 0px));\n    --dialog-bottom: max(12px, env(safe-area-inset-bottom, 0px));\n    --dialog-space: calc(var(--dialog-viewport) - var(--dialog-top) - var(--dialog-bottom));\n    margin-block: var(--dialog-top) var(--dialog-bottom) !important;\n    max-height: var(--dialog-space);\n  }\n  /* Bound the scroll body directly as well; older Safari can miss the flex parent\'s cap. */\n  [data-testid="stDialog"] [role="dialog"] > div:nth-child(2) {\n    max-height: calc(var(--dialog-space) - 108px);\n    padding-bottom: max(24px, env(safe-area-inset-bottom, 0px));\n  }\n  @supports (height: 100svh) {\n    [data-testid="stDialog"] [role="dialog"] { --dialog-viewport: 100svh; }\n  }\n}\n.findings { list-style: none; padding: 0; margin: 0; display: grid; gap: .6rem; }\n.findings li { padding: .65rem .8rem; border: 1px solid var(--line); background: #162137; }\n.findings strong { color: var(--mint); }\n.findings p { margin: .22rem 0 0; color: var(--ink); line-height: 1.65; }\n@media (prefers-reduced-motion: reduce) {\n  [data-testid="stAppViewContainer"] *, [data-testid="stDialog"] * { animation-duration: .01ms !important; transition-duration: .01ms !important; }\n}\n'
st.html(f"<style>{CSS}</style>")
if "page" not in st.session_state:
    reset()
for check in STAIN_CHECKS:
    st.session_state.setdefault(check, False)

{"intro": intro, "briefing": briefing, "lab": lab, "result": result}[st.session_state.page]()
