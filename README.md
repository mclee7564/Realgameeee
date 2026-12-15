# CASE 307 : 사라진 연구 기록

연구소 307호에서 사라진 연구 기록을 찾는 2D 픽셀 과학 추리게임입니다. 잉크 비교, 속력 계산, 열팽창, 마른 얼룩을 조사하고 네 용의자 중 한 명을 선택하세요. 마른 얼룩은 pH 시험지 결과와 청소 기록을 모두 확인해야 조사 완료로 표시됩니다.

## 내 컴퓨터에서 실행

Python 3.11 이상을 권장합니다. ZIP을 풀고 `CASE307` 폴더에서 아래 명령을 실행합니다.

```bash
python -m pip install -r requirements.txt
python -m streamlit run main.py
```

## GitHub와 Streamlit Community Cloud에서 실행

1. GitHub 저장소를 만들고, `CASE307` **안에 있는** `main.py`, `game.css`, `requirements.txt`, `README.md`, `assets/`를 저장소 최상위에 업로드합니다. ZIP 자체만 올리는 방식은 작동하지 않습니다.
2. [Streamlit Community Cloud](https://share.streamlit.io/)에 로그인하고 GitHub 저장소와 브랜치를 선택합니다.
3. 앱의 진입 파일(Main file path)에 `main.py`를 입력하고 배포합니다. 별도의 환경 변수나 비밀 키는 필요하지 않습니다.

```text
CASE307/
├── main.py
├── game.css
├── requirements.txt
├── README.md
└── assets/
    ├── suspect_doyoon.png
    ├── suspect_seoyeon.png
    ├── suspect_minjun.png
    ├── suspect_grandpa.png
    ├── background_start.png
    ├── background_lab.png
    ├── background_storage.png
    ├── ink_comparison.png
    ├── ph_strip_stain.png
    ├── ph_strip_cleaner.png
    └── citric_cleaner_label.png
```

발표는 가로 화면을 권장합니다. 조사한 증거와 계산 결과는 같은 게임 세션에서 패널을 닫거나 오답을 선택해도 유지됩니다. 브라우저 새로고침이나 새 탭에서는 새 게임이 시작됩니다. 이미지는 `main.py` 위치를 기준으로 읽으며, 이미지가 없으면 배경색 또는 대체 표시를 사용합니다.

잉크 및 pH 시험지 비교는 이 게임을 위해 제작한 가상 시료이며, 실제 실험 측정값이 아닙니다.
