# 소개 사이트 독립·개편 계획

> 작성일: 2026-11-28 · 상태: P0–P5·P7 완료, P6(Hive 저장소 쪽) 대기 · 규칙: [AGENTS.md](../AGENTS.md)

## 목표

1. 사이트를 Hive 하네스 저장소·npm 출시·보안 CI와 분리해 이 저장소만으로 배포.
2. Hive 새 버전이 나올 때마다 버전 번호뿐 아니라 "What's new"와 대화 비교, 영향받는 구역 내용까지 갱신.
3. Hive 전체 버전 이력을 조사해 현재 존재하는 기능의 의도를 이해하고, 처음 온 사람과 업데이트하는 사람 모두에게 대화 예시로 보여 줌.
4. 사람이 만든 듯한 디자인으로 개편: 금지 규칙, Lucide 아이콘, 실제 제공자 아이콘, Apple 구성 참고.

## 단계

| 단계 | 내용 | 완료 기준 | 상태 |
| --- | --- | --- | --- |
| P0 | 새 저장소 생성, `website/` 9개 커밋 이력 이전, 로고 복사, 단독 빌드, Hive 프로젝트 설정 | `python build.py` 결과가 현재 운영 사이트와 같은 크기(598,142바이트) | 완료 |
| P1 | GitHub `gvm1229/aigent-hive-website` 생성·push, Vercel 프로젝트를 새 저장소로 다시 연결(Root Directory 비움, 루트 밖 파일 포함 끔, 보존 4종 1일 유지 확인) | 새 저장소 `main` push로 운영 배포 | 완료 |
| P2 | Hive 버전 이력 전수 조사 → [`docs/feature-inventory.md`](feature-inventory.md) | 현재 최신 안정판에 있는 기능마다 의도·도입 버전·버전별 개선·기본 Codex/Claude Code 대비 차이·근거 경로. 폐기 기능은 별도 "표시 금지" 목록 | 완료 |
| P3 | 정보 구조와 문구 계획, Fable 5.2 검토 | 아래 "구성" 확정, 검토 지적 반영 기록 | 완료 |
| P4 | 디자인 체계와 구현, Fable 5.2 검토 | 금지 규칙 0건, Lucide·제공자 아이콘 적용, 한·영·일 3개 언어 유지, 휴대폰 폭 가로 스크롤 0 | 완료 |
| P5 | 버전 내용 데이터화와 가벼운 CI | 아래 "버전 갱신 구조" 동작, CI 1분 이내 | 완료 |
| P6 | Hive 저장소 연동(그쪽 저장소 작업) | 아래 "Hive 저장소 쪽 변경" 반영, Hive에서 `website/` 삭제 | 대기 |
| P7 | 브라우저 검증과 운영 배포 | 데스크톱·휴대폰 화면, 링크, 언어 전환, 운영 주소 확인 | 완료 |

## 구성(P3에서 확정 → [`site-structure.md`](site-structure.md))

Apple MacBook Pro 디스플레이 페이지처럼 "얼마나 좋아졌는지"를 먼저, 그다음 기능을 보여 주고, "Mac does that" 페이지처럼 넘어오는 사람의 질문과 얻는 이점을 정리.

1. 첫 화면: 한 문장 가치, 설치 한 줄, 지원 앱 실제 아이콘.
2. 업데이트하는 사람용 "What's new": 최신 버전이 이전 버전보다 나아진 점, 이전·최신 대화 비교.
3. 처음 온 사람용 "Hive가 하는 일": 기능별 기본 Codex·Claude Code 대화와 Hive 대화 비교.
4. 넘어오는 사람 FAQ와 이점("Hive does that" 형식).
5. 지원 앱별 되는 것·검증 중인 것(제공자 아이콘).
6. 설치와 버전 기록.

## 버전 갱신 구조(P5)

- 버전 내용은 이 저장소 `content/releases/<version>.json`에 둠: 요약, What's new 항목, 이전·최신 대화 장면, 영향받는 다른 구역 메모, 3개 언어 문구.
- 사이트가 보여 주는 최신 버전 = 내용 파일이 있는 가장 높은 버전. npm 번호만 바뀌고 내용이 없으면 사이트 번호도 바뀌지 않음(번호만 오르고 내용은 옛 버전인 혼란 방지).
- 매일 1회 예약 CI: npm `aigent-hive` 최신 안정판에 맞는 내용 파일이 없으면 실패로 표시해 누락을 알림. 빌드·배포 자체는 막지 않음.
- 내용 파일을 `main`에 합치면 Vercel이 바로 배포하므로 별도 Deploy Hook 불필요.

## Hive 저장소 쪽 변경(P6, `aigent-hive`에서 진행)

- 안정판 출시 완료 기준에 "사이트 내용 갱신" 추가: 해당 버전 `content/releases/<version>.json`과 영향 구역 수정이 이 저장소 `main`에 합쳐지고 운영 사이트에 그 버전이 보여야 출시 완료.
- `release-publish.yml` 끝에 게시 뒤 확인 단계: 운영 사이트에 새 버전이 보이는지 확인, 없으면 그 단계만 실패 표시. npm 게시는 막지 않음.
- `website/` 삭제, README·문서 링크를 새 저장소와 운영 주소로 교체.
- 디자인·사이트 코드는 Hive 저장소에 두지 않음.

## 기록

- 2026-11-28: P0 완료. 이력은 `git subtree split`이 너무 느려 9개 커밋을 원래 작성자·날짜·메시지로 재생해 이전(각 커밋 본문에 원래 커밋 해시 기록).
- 2026-11-28: P1 — GitHub `gvm1229/aigent-hive-website`(public) 생성·`main` push. Vercel Git 연결을 `gvm1229/aigent-hive` → 새 저장소로 교체, Root Directory 비움, "Include files outside the root directory" 끔, 보존 4종 1일 확인.
- 2026-11-28: P1 완료 — 새 저장소 커밋 `docs: record P1...`이 Production 배포(Ready), https://aigent-hive-website.vercel.app/ 응답 200·598,142바이트로 로컬 빌드와 일치.
- 2026-11-28: P2 완료 — 하위 에이전트 3개(0.8~0.12, 0.13~0.16.1 출시 안내문, 0.16.1 현재 기능·폐기 목록)로 읽기 전용 조사 → `docs/feature-inventory.md`. 결정: 0.16.0 실험 기능 `hive msg`는 "진행 중 기능 표시 금지" 규칙에 따라 새 사이트에서 뺌.
- 2026-11-28: P3 완료 — Fable 5.2 1차 검토(구성·시각 체계) 반영, 확정 구성과 반영·판단 기록은 `docs/site-structure.md`. 방향 A(편집형 사양서)를 운영 페이지로, B(작업대)를 `/variants/b/` 비교 페이지로 만들기로 함.
- 2026-11-28: P4 — 방향 A로 구현, Fable 5.2 2차 검토(규칙 위반 2건·개선 10개) 반영, 기록은 `site-structure.md`. 페이지는 빌드 때 언어별(`/`, `/ko/`, `/ja/`) 정적 생성, B는 `/variants/b/`.
- 2026-11-28: P5 — `content/releases/0.15.3·0.16.0·0.16.1.json`, `content/site.json`, `build.py` 내용 검사(언어 3개·장면 id·`previous` 연결), CI `build`(push·PR)와 `release-content`(매일, npm 최신 정식판 내용 파일 확인). 페이지마다 `<meta name="aigent-hive-version">`로 사이트 버전 표시(P6의 게시 뒤 확인용).
- 2026-11-28: P7 완료 — 내장 브라우저(Windows 11)에서 로컬·운영 모두 확인: 데스크톱(약 800·1024·1280px)과 휴대폰 375px에서 가로 스크롤 0, `/`→`/ko/` 자동 이동·`?lang=ja` 이동·언어 메뉴 저장, 버전 고르기·장면 탭 키보드 조작, 깨진 이미지 0, 외부 링크 응답 200. 운영 `/`, `/ko/`, `/ja/`, `/variants/b/ko/` 200, meta 버전 0.16.1. CI `build` 9초·`release-content` 수동 실행 10초 성공. 미확인: macOS·iOS Safari·Firefox 실제 기기, 화면 낭독기 실사용.
- 2026-11-28: 배포 독립 규칙(사용자 승인) `AGENTS.md`에 추가. 확인: GitHub `gvm1229/aigent-hive-website` 규칙 집합 0개·`main` 브랜치 보호 없음(`gh api` rulesets·branches/main/protection 404), Vercel Build and Deployment → Deployment Checks "No checks configured"(꺼짐). CI `build`·`release-content`는 보고만 하고 배포를 막지 않음.
