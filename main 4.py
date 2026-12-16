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
    for key, value in dict(page="intro", panel=None, clues=set(), solved=False, tried=False, verdict=None, ph_checked=False, cleanup_checked=False).items():
        st.session_state[key] = value
    st.session_state.pop("answer", None)


def open_panel(panel):
    st.session_state.panel = panel
    if panel in CLUES and panel != 4:
        st.session_state.clues = st.session_state.clues | {panel}


def inspect_stain(key):
    st.session_state[key] = True
    if 4 not in st.session_state.clues and all(st.session_state[check] for check in STAIN_CHECKS):
        st.session_state.clues = st.session_state.clues | {4}
        st.rerun()


def close_panel():
    st.session_state.panel = None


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


def dossiers(compact=False):
    cards = ''.join(dossier(index, s, 'h3' if compact else 'h2') for index, s in enumerate(SUSPECTS, 1))
    st.html(f'<div class="dossiers{" compact" if compact else ""}">{cards}</div>')


@st.dialog("증거 1: 번진 메모지", width="large", on_dismiss=close_panel)
def ink_panel():
    captions = ''.join(f'<span>{name}</span>' for name in ("현장 메모", *(s['name'] for s in SUSPECTS)))
    st.html(f'''
        <p>현장 메모 한 장과 네 용의자의 볼펜을 같은 종이, 같은 용매, 같은 시간 조건에서 비교했어요.</p>
        <figure class="ink">
            {picture('ink_comparison.png', '현장 메모와 네 용의자의 잉크 시료를 나란히 놓은 사진', 'ink-sheet')}
            <figcaption>{captions}</figcaption>
        </figure>
        <p class="science"><strong>잉크의 성질과 용해도</strong><br>잉크의 성분이 용매에 녹는 정도는 서로 다를 수 있어요.</p>''')


@st.dialog("증거 2: 숫자가 적힌 메모", on_dismiss=close_panel)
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


@st.dialog("증거 3: 길어진 금속 막대", width="large", on_dismiss=close_panel)
def expansion_panel():
    st.html(f'''
        <div class="storage-view">{picture('background_storage.png', '금속 막대가 발견된 보관실', 'storage-image')}</div>
        <p>보관함 앞 작업대에서 금속 막대를 찾았어요. 한쪽 끝을 평소 위치에 맞추자, 반대쪽 끝이 작업대의 기준 표시를 조금 넘어 있었어요.</p>
        <div class="rod-chart" role="img" aria-label="길이 비교: 발견 직후 막대가 평소보다 길어요. 차이를 확대해 그렸어요.">
            <div><span>평소 길이</span><i></i></div><div><span>발견 직후</span><i></i></div>
        </div>
        <p class="science"><strong>열팽창</strong><br>금속은 온도가 올라가면 길이가 조금 늘어나요. 막대 길이만으로는 무엇이 데웠는지, 누가 가까이 있었는지 알 수 없어요.</p>''')


@st.dialog("수사 메모", width="large", on_dismiss=close_panel)
def notebook_panel():
    dossiers(compact=True)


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


@st.dialog("증거 4: 보관함 앞의 마른 얼룩", width="large", on_dismiss=close_panel)
def stain_panel():
    st.html('<p>보관함 앞 바닥에 마른 얼룩이 남아 있어요. 물에 녹인 얼룩 시료와 세척대에 비치된 공용 물때 제거제 시료를 시험지로 각각 살펴볼 수 있어요.</p>')
    with st.container(key="stain_actions"):
        if st.button("pH 시험지로 비교", key="compare_ph"):
            inspect_stain("ph_checked")
        if st.button("청소 기록 보기", key="show_cleanup"):
            inspect_stain("cleanup_checked")
    checked = sum(st.session_state[key] for key in STAIN_CHECKS)
    status = "조사 완료" if checked == len(STAIN_CHECKS) else f"확인 항목 {checked} / {len(STAIN_CHECKS)}"
    st.html(f'<p class="stain-status" role="status">{status}</p>')
    if st.session_state.ph_checked:
        ph_comparison()
    if st.session_state.cleanup_checked:
        cleanup_table()


@st.dialog("최종 추리", width="large", on_dismiss=close_panel)
def accusation_panel():
    st.html('<p>네 증거를 함께 고려해 한 명을 선택해 주세요. 라이터 같은 소지품 하나만으로는 범인을 단정할 수 없어요.</p>')
    with st.container(key="lineup"):
        for index, s in enumerate(SUSPECTS, 1):
            with st.container(key=f'lineup_{s["id"]}'):
                st.html(f'<div class="compact">{dossier(index, s, "h3", show_profile=False)}</div>')
                if st.button(f'{s["name"]} 선택', key=f'pick_{s["id"]}', width="stretch"):
                    accuse(s['id'])
                    st.rerun()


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
    count = len(st.session_state.clues)
    scene_art("background_lab.png", "lab_scene")
    with st.container(key="lab"):
        with st.container(key="lab_header"):
            st.html('''<header><p class="kicker">CASE 307 / 현장 조사</p><h1>307호 연구실</h1></header>''')
            st.button("수사 메모", key="notebook", on_click=open_panel, args=("notebook",))
        with st.container(key="lab_scene"):
            st.html('<div class="scene-stamp" aria-hidden="true">◉　307호 · 현장 확보</div>')
            with st.container(key="hotspots"):
                for n, name in CLUES.items():
                    marker = "✓" if n in st.session_state.clues else f"0{n}"
                    st.button(f"{marker}　{name}", key=f"clue_{n}", on_click=open_panel, args=(n,), width="stretch")
        with st.container(key="lab_footer"):
            pips = "".join(f'<i class="{"filled" if n in st.session_state.clues else ""}"></i>' for n in CLUES)
            hint = "모든 증거를 조사하면 열려요." if count < len(CLUES) else "모든 증거를 조사했어요."
            st.html(f'<div role="status"><div class="progress-status"><span class="kicker">증거 조사</span><span class="pips" aria-hidden="true">{pips}</span><strong>{count} / {len(CLUES)}</strong></div><small class="progress-hint">{hint}</small></div>')
            st.button("범인 추리하기", key="accusation", type="primary", disabled=count != len(CLUES), on_click=open_panel, args=("accusation",))

    panels = {1: ink_panel, 2: number_panel, 3: expansion_panel, 4: stain_panel, "notebook": notebook_panel, "accusation": accusation_panel}
    panel = st.session_state.panel
    if panel in panels:
        panels[panel]()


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


CSS = (APP_DIR / "game.css").read_text(encoding="utf-8")
st.html(f"<style>{CSS}</style>")
if "page" not in st.session_state:
    reset()
for check in STAIN_CHECKS:
    st.session_state.setdefault(check, False)

{"intro": intro, "briefing": briefing, "lab": lab, "result": result}[st.session_state.page]()
