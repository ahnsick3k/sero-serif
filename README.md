# Sero Serif · 세로 세리프

[![Sero Serif 세로 세리프](docs/assets/cover.png)](https://ahnsick3k.github.io/sero-serif/)

**[직접 써보기](https://ahnsick3k.github.io/sero-serif/) · [다운로드](https://github.com/ahnsick3k/sero-serif/releases/tag/v0.3.3) · [문제 제보](https://github.com/ahnsick3k/sero-serif/issues)**

세로 세리프는 한글과 영문을 한 줄에 넣기 위해 만든 제목용 가변 글꼴입니다. 고운바탕의 곡선을 살리면서 한글의 폭을 좁혔습니다. 가로획은 가늘게 두고 세로획에는 무게를 실어 Instrument Serif의 길쭉한 영문과 어울리도록 했습니다.

Sero Serif is a condensed variable display typeface for Hangul and Latin. It pairs reworked Gowun Batang forms with a Latin alphabet adapted from Instrument Serif. This is an independent project. The initial public beta covers all 11,172 modern precomposed Hangul syllables.

## 사용하기

| 파일 | 용도 |
| --- | --- |
| [SeroSerif-VF.ttf](https://ahnsick3k.github.io/sero-serif/fonts/SeroSerif-VF.ttf) | 설치용 가변 글꼴 |
| [SeroSerif-VF.woff2](https://ahnsick3k.github.io/sero-serif/fonts/SeroSerif-VF.woff2) | 웹사이트에 직접 호스팅할 전체 글꼴 |
| [OFL.txt](OFL.txt) | 글꼴 저작권 및 라이선스 |

글꼴 메뉴에서 **세로 세리프** 또는 **Sero Serif**를 선택하세요. 굵기(`wght`)는 100–900, 폭(`wdth`)은 80–100입니다. 기본값은 400과 100입니다. 한영 제목에는 400과 84를 권합니다. 저장소의 Specimen 파일은 소개 페이지에서만 쓰는 일부 글자 모음입니다.

### 웹폰트

WOFF2를 CSS 파일과 같은 폴더에 저장하고 아래와 같이 적용하세요. 배포할 때 OFL.txt를 함께 보관해 주세요.

```css
@font-face {
  font-family: "Sero Serif";
  src: url("./SeroSerif-VF.woff2") format("woff2");
  font-weight: 100 900;
  font-stretch: 80% 100%;
  font-display: swap;
}
h1 {
  font-family: "Sero Serif", serif;
  font-weight: 400;
  font-stretch: 84%;
}
```

## 시험판 안내

0.3.3에서는 ‘럐’와 받침이 있는 27자의 ㅒ에서 세로획이 끊기고 뭉치던 문제를 고쳤습니다. 0.3.2에서는 ‘랴·리·릐’의 초성 ㄹ을 이전 가로·세로의 약 95%로 줄이고, ‘릐’의 가로획을 완만하게 다듬었습니다. 세 글자의 폭은 유지했습니다. 0.3.1에서는 초성 ‘ㄹ’이 모음 옆에서 좁아지던 문제를 고쳤습니다. 0.3에서는 ‘라’의 위쪽 꺾임을 안으로 들이고 마지막 획을 곡선으로 다듬었습니다. 조합에 따라 일부 획이 붙을 수 있습니다. 이전 시험판에서는 굵기 400·폭 84에서 외곽선이 닿는 한글 57자가 자동 검사에서 확인되었습니다. 접촉이 모두 오류인 것은 아니며 작은 크기나 폭이 좁은 굵은 글자에서는 개별 확인이 필요합니다. 확장 라틴과 일부 기호에는 가변 축이 적용되지 않습니다. 가로쓰기 제목에 최적화했습니다.

글꼴 문제를 발견하면 사용한 글자, 굵기, 폭, 크기, 앱 이름과 화면을 이슈에 남겨 주세요.

## Build

Use Python 3.9 or later and a C++17 compiler on macOS or Linux. The original input fonts and their licenses are included in [tools/source](tools/source). The following commands rebuild the fonts and the line drawing and run the Hangul checks.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python tools/build.py
python tools/webfonts.py
python tools/art.py
python tools/verify.py
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

For a targeted 0.3.3 build that preserves the 0.3.2 outlines of every other glyph, replace the full build step above with the following commands before generating the webfonts. This avoids small differences from floating-point rounding across compilers.

```sh
git show v0.3.2:docs/fonts/SeroSerif-VF.ttf > .venv/sero-032.ttf
python tools/build.py --proof
python tools/update_033.py .venv/sero-032.ttf
```

Open [the local specimen](http://127.0.0.1:8000). After editing the examples, rebuild the small first-load font with `python tools/webfonts.py --subset`.

## Credits and licensing

- [Gowun Batang](https://github.com/yangheeryu/Gowun-Batang) by Yanghee Ryu. Copyright 2021 The Gowun Batang Project Authors.
- [Instrument Serif](https://github.com/Instrument/instrument-serif) by Rodrigo Fuenzalida for Instrument. Copyright 2022 The Instrument Serif Project Authors. [Google Fonts distribution](https://github.com/google/fonts/tree/main/ofl/instrumentserif).
- Sero Serif and its font build sources are distributed under the [SIL Open Font License 1.1](OFL.txt). Modified outlines, proportions, spacing and variable axes are independent of the upstream releases.
- The original HTML, CSS and JavaScript for the specimen site are available under the [MIT License](docs/LICENSE.txt). Font files and upstream materials retain their own licenses.
