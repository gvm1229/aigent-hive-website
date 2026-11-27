# Aigent Hive 소개 사이트

[Aigent Hive](https://github.com/gvm1229/aigent-hive)(npm `aigent-hive`) 소개 사이트. 운영 주소: https://aigent-hive-website.vercel.app/

처음 온 사람에게는 기본 Codex·Claude Code·Antigravity와 Hive를 얹었을 때의 차이를, 업데이트하는 사람에게는 쓰던 버전에서 최신 버전까지 달라진 점을 대화 예시로 보여 줌. 규칙은 [AGENTS.md](AGENTS.md), 계획은 [docs/PLAN.md](docs/PLAN.md).

## 구성

| 경로 | 역할 |
| --- | --- |
| `content/releases/<버전>.json` | 버전별 내용: 요약, 달라진 점(새 기능·개선·수정), 이전 버전과의 대화 비교 장면, 영향 구역 메모. 한·영·일 |
| `content/site.json` | 버전과 무관한 내용: 화면 문구, 기본 앱 vs Hive 장면, 앱별 지원 표, 질문, 설치 명령(`{v}` 자리에 최신 버전) |
| `src/style.css`, `src/style-b.css`, `src/app.js` | 디자인 A(운영), B(비교용 덧씌움), 동작 |
| `assets/icons/` | Lucide 아이콘(lucide-static 0.469.0, ISC) |
| `assets/brands/` | 제공자 아이콘(@lobehub/icons-static-svg 1.106.0, MIT) |
| `build.py` | 내용 검사 뒤 언어별 정적 페이지 생성. 표준 라이브러리만 사용 |
| `scripts/check_npm_release.py` | npm 최신 정식판의 내용 파일이 있는지 확인 |
| `dist/` | 생성 결과, Git 추적 제외 |

## 만들기와 확인

```console
python build.py
python -m http.server 8765 --directory dist
```

- 결과: `dist/index.html`(영어), `dist/ko/index.html`, `dist/ja/index.html`, 디자인 B 비교 페이지 `dist/variants/b/…`(검색 제외)
- 첫 방문: 루트(`/`)에서 저장된 언어 또는 브라우저 언어가 한국어·일본어면 `/ko/`·`/ja/`로 이동. 옛 주소 `?lang=ja`도 이동
- 스크립트 없이도 모든 글이 보임. 스크립트는 탭·버전 고르기·복사·화면 밝기 전환만 담당

## 새 Hive 버전이 나오면

1. `content/releases/<새 버전>.json` 추가: `previous`는 바로 앞 버전, `changes`는 출시 안내문의 사용자 기능만(진행 중·실험 기능 제외), 이전 버전과의 대화 장면, 3개 언어.
2. 새 기능·변경이 닿는 다른 구역(`content/site.json`의 장면·지원 표·질문)도 함께 고침. 번호만 올리지 않음.
3. `python build.py`가 통과하면 `main`에 push. Vercel이 바로 배포.

- 사이트 버전 = 내용 파일이 있는 가장 높은 버전. 파일이 없으면 npm 번호가 올라가도 사이트는 그대로.
- 기계 확인용 표시: 모든 페이지 `<meta name="aigent-hive-version" content="<버전>">`. 예: `curl -s https://aigent-hive-website.vercel.app/ | grep -o 'aigent-hive-version" content="[^"]*'`
- 매일 예약 CI(`release-content`)가 npm 최신 정식판의 내용 파일이 없으면 실패로 알림. 빌드·배포는 막지 않음.
- push·PR CI(`build`)는 `python build.py`만 실행(1분 이내).

## Vercel 배포

설정 파일: [`vercel.json`](vercel.json). 프로젝트 `aigent-hive-website`(팀 `gvm1229s-projects`, Hobby), 이 저장소 `main`만 배포.

| 항목 | 값 |
| --- | --- |
| Root Directory | 비움(저장소 루트) |
| 루트 밖 파일 포함 | 끔 |
| 만들기 명령 | `python3 build.py` |
| 결과 폴더 | `dist` |
| 배포 브랜치 | `main`만, 미리보기 배포 없음 |
| 배포 보존 기간 | Canceled·Errored·Pre-Production·Production 모두 1일(대시보드에서만 설정 가능) |
