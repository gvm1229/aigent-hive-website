# Hive 기능 목록(정식 0.16.1 기준)

> 작성일: 2026-11-28 · 조사 대상: `gvm1229/aigent-hive` 태그 `v0.16.1`(커밋 `4259d40c`) · 계획: [PLAN.md](PLAN.md) P2
>
> 근거 경로는 모두 `aigent-hive` 저장소 기준. 조사는 읽기 전용으로 했고 그 저장소는 바꾸지 않음.

## 이 문서를 쓰는 법

- 사이트에 보여 줄 수 있는 기능은 아래 "보여 줄 수 있는 기능" 표에 있는 것뿐.
- "표시 금지" 목록에 있는 이름·기능·버전은 사이트 어디에도 쓰지 않음.
- 호스트 상태 표기: **확인**(실제 앱에서 확인한 근거 있음) · **동작**(어댑터 포함·출시, 이 버전 실제 앱 확인 근거 없음) · **미검증** · **미지원**.
- 0.16.1 근거 문단 요지: 실제 Codex·Claude Code·Antigravity 설치 갱신은 Windows 11 PC 1대에서 확인. Codex 실행 자체는 미확인, Claude Code 구독 동작 미검증, macOS·Linux 실제 앱 갱신·실시간 사용량 감지·실제 앱 안 Skill 표시는 증명 안 됨(`README.md` 0.16.1 근거 문단, `docs/facts/en/supported-hosts.md`).
- 버전 히스토리 원문: `docs/releases/<버전>.md`, `docs/releases/<버전>.subscriber.ko.md`. 0.11.2·0.13.2는 정식 출시 안 됨(초안·시험판만).

## 보여 줄 수 있는 기능

| # | 기능 | 의도(누구의 어떤 문제를 푸는지) | 도입 | 버전별 개선 | 기본 앱 대비 차이(Codex · Claude Code · Antigravity) | 호스트 상태 | 근거 |
|---|---|---|---|---|---|---|---|
| F1 | 모든 OS 설치 | Node 없이도 한 줄로 설치 | 0.8.0 | 0.8.0 npm·curl·PowerShell·cmd 설치, SHA-256 확인 | 기본 앱과 무관. 세 앱에 같은 `hive` 하나 | macOS arm64·Linux x64·Windows x64 공개 시험 수용, macOS Intel·Linux arm64는 후보 빌드만. macOS 임시 서명, Windows 미서명 | `README.md` Supported targets, `docs/guides/code-signing-policy.md`, `docs/releases/0.8.0.md` |
| F2 | 여러 앱 한 번에 설정 | 앱마다 따로 하던 설정을 한 번에 | 0.8.0(전역 설정) | 0.10.2 첫 `hive update`가 호스트 선택, 0.14.0 터미널 질문 설정(모델 호출 없음·이어 하기), 0.15.2 여러 앱 한 번에(`1,2`)·Antigravity CLI 1.2.x 지원·Claude 깨진 등록 복구 | 기본: 앱마다 손으로 설정. Hive: 미리보기 뒤 한 번 적용, 답 저장·재사용 | Codex·Claude Code 동작, Antigravity CLI `>=1.1.7 <2.0.0` | `docs/releases/0.14.0.md` SCOPE-01·02, `0.15.2.md` SCOPE-05~07, `docs/facts/en/multi-host-user-install.md` |
| F3 | 에이전트가 하는 프로젝트 설정 | AGENTS.md·CLAUDE.md를 손으로 쓰지 않게 | 0.9.0(`project-setup`) | 0.11.1 기본 프로젝트 Skill 선택, 0.15.1 언어·프레임워크·명령 자동 감지·짧은 지침·내 규칙 보존, 0.15.3 대화로 설정(빈 폴더 질문 하나씩, 기존 저장소는 제안 하나) | 기본: 지침 파일 직접 작성. Hive: 감지→제안→미리보기→적용, Hive 표시 밖 내 글 보존 | 세 앱 어댑터, 실제 앱 근거 없음(동작) | `0.15.1.md` SCOPE-01·02, `0.15.3.md` SCOPE-07·08, `docs/skills.md` |
| F4 | 프로젝트·전역 지식(Wiki) | 세션·앱이 바뀌어도 선호·결정을 다시 설명하지 않게 | 0.8.0(전역 색인), 0.9.0(Wiki·자동 조회) | 0.9.3 다른 프로젝트 지식 격리·이름 지정 조회, 0.15.1 AI 자체 기억 대신 Hive Markdown, 0.15.3 한 번에 최대 8개 저장(하나라도 거부되면 전부 취소)·주제 묶음(최대 16개 함께)·짧은 한국어 검색어(40문항 중 22→32), 0.16.1 지운 폴더·잡파일·끊긴 기록·남은 잠금이 막지 않음 | 기본: 앱마다 따로, 안 보이는 기억. Hive: 세 앱·여러 프로젝트가 같은 Markdown 지식 공유, 직접 읽고 고칠 수 있음 | 호스트 무관 CLI. 5만 조각 부하 시험(새로 p95 170ms) | `docs/decisions/ADR-0016-global-knowledge-rag.md`, `0.15.3.md` SCOPE-01~06, `0.16.1.md` SCOPE-01~06 |
| F5 | 요청마다 지식 자동 전달 | 에이전트가 조회를 잊어도 선호가 지켜지게 | 0.16.0 | — | Claude Code: 요청마다 일치 지식 최대 5개(4KiB)를 함께 전달, 읽기만 함. 끄기 `HIVE_KNOWLEDGE_PROMPT_CONTEXT=off` | **Claude Code 전용**. Codex·Antigravity는 이 훅 없음 | `0.16.0.md` SCOPE-15, `harness/plugins/aigent-hive/README.md` |
| F6 | 뜻으로 찾는 검색(선택) | 다른 낱말·다른 언어로 써도 찾게 | 0.10.0 | 0.12.0 검색 오류 원인 설명·이전 색인 유지 | 기본: 없음. Hive: 내 컴퓨터에서만 도는 의미 검색, 한국어 질문으로 영어 문서 찾기 | 3개 OS 수용(0.10.0-test.6), 동의 전 꺼짐, Python 3.12/3.13 필요 | `docs/guides/vector-search.md`, `0.10.0.md` VEC10-01~04 |
| F7 | 다른 컴퓨터로 지식 옮기기 | 새 PC에서도 같은 기억 | 0.9.0(`.hivekb`) | 0.9.5 OS별 명령, 0.10.0 여러 파일 합치기·충돌 한 번에 질문, 0.16.0 `knowledge-manage`로 통합 | 기본: 없음. Hive: 확인값이 붙은 묶음, 미리보기·충돌 검토 뒤 적용, 비밀·색인·절대 경로 제외 | 호스트 무관 | `docs/guides/knowledge-transfer.md`, `0.10.0.md` |
| F8 | 사용량 보호 | 구독 한도를 모르는 사이 다 쓰지 않게 | 0.9.0 | 0.10.1 같은 세션에 바로 적용, 0.10.3 멈춤 자동 회복, 0.11.0 초기화 감지 차단, 0.12.0 0% 차단, 0.14.0 0~99% 기준·새 설치 자동 중지 꺼짐, 0.15.3 5시간·주간 한도 따로, 0.16.0 앱 화면과 같은 숫자(Claude 사용 %, Codex·Antigravity 남은 %)·읽기 실패 시 원인·해결 안내 뒤 계속 | 기본: 한도에서 그냥 멈춤. Hive: 내가 정한 기준 아래면 새 자동 작업 시작 전 차단 | Codex 기본 감지, Claude는 상태 표시줄 연결 필요(F9), Antigravity 기준값 하나·1.2 실제 앱 미검증. 0%여도 추가 요금 0 보장 아님 | `docs/guides/installed-usage-guard.md`, `0.15.3.md` SCOPE-13·14, `0.16.0.md` SCOPE-08·11·13 |
| F9 | Claude Code 사용량 연결 | Claude 사용량도 보호에 쓰게 | 0.16.0 | — | `~/.claude/settings.json`의 `statusLine`만, 미리보기·승인 뒤 변경, 기존 표시줄 유지, 되돌리기 가능 | 터미널 Claude Code 동작, 데스크톱 앱 Code 탭 미확인 | `0.16.0.md` SCOPE-09, COMPAT-05 |
| F10 | Windows Codex 작업 중 멈춤(선택) | 새로 받은 사용량이 모르는 사이 타지 않게 | 0.13.0 | 0.13.1 기준값으로도 멈춤·잘못된 멈춤 감소·안내 창 정보 추가, 0.14.0 별도 동의 | 기본: 없음. Hive: 실제 초기화·60초 읽기 공백·기준값 도달 때 실행 중 Codex 작업에 멈춤 요청 1회, 닫기만 있는 안내 창, 앱은 종료 안 함 | **Windows 11 x64 Codex 앱만**, 다른 OS·앱·원격 미지원 | `0.13.0.md` SCOPE-01·02, `0.13.1.md`, `docs/guides/installed-usage-guard.md` |
| F11 | Discord 알림(선택) | 자리 비운 사이 사용량 멈춤 알기 | 0.9.0 | 0.16.0 잘못된 "회복 대기" 알림 제거 | 기본: 없음. Hive: 웹훅 이름만 저장, 원문 프롬프트·비밀 미전송 | 호스트 무관 | `docs/facts/en/host-external-integrations.md` |
| F12 | 바꾸기 전 자동 백업 | 업데이트가 잘못돼도 되돌리게 | 0.16.0 | 0.16.1 0.16.0에서 올려도 자료 보존 | 기본: 없음. Hive: 설치·갱신·제거 전에 설정·프로젝트 목록·바뀔 파일·`~/.claude/settings.json`을 `~/hive-backups`에 복사, 복원은 미리보기부터, 자동 삭제 없음. 지식 전체·`hive setup` 변경은 범위 밖 | 세 앱 | `0.16.0.md` SCOPE-14, COMPAT-10 |
| F13 | 안전한 업데이트 | 몰래 바뀌지 않는 업데이트 | 0.8.0 | 0.9.5 시험판은 명시 선택, 0.10.0 어느 버전에서든 바로 갱신, 0.10.2 이미 최신이어도 Skill 다시 맞춤, 0.16.0 0.15.x 설치 인식 | 기본 앱 무관. 확인·미리보기·기록·복구, 몰래 설치 없음, 매일 확인은 선택 | 세 앱 | `docs/guides/release-update.md`, `0.10.0.md` SKM10-01 |
| F14 | 자료를 남기는 제거·저장 공간 정리 | 지워도 다시 깔면 그대로 | 0.9.0(`hive uninstall`) | 0.14.0 미리보기, 0.14.1 `hive storage`·`hive prune` | 기본 앱 무관 | 세 앱 | `0.14.0.md` SCOPE-04, `0.14.1.md` SCOPE-04 |
| F15 | 읽기 쉬운 명령 결과·오타 제안 | 터미널 결과를 사람 말로 | 0.15.1 | 0.15.3 오타 제안(`hive instal`→`install`)·묶은 도움말·번호 질문 | 기본 앱 무관 | 호스트 무관 | `0.15.1.md` SCOPE-04, `0.15.3.md` SCOPE-10·11·15 |
| F16 | 진행 저장과 이어 하기(`run`) | 세션이 끝나도 하던 일을 이어서 | 0.9.0(`run-*` 3개) | 0.16.0 `run` 하나로 통합 | 기본: 세션 끝나면 맥락 사라짐. Hive: 진행·역할 넘김을 Markdown으로 저장, 새 세션에서 이어 하기 | 세 앱 어댑터(동작) | `docs/architecture/run-lifecycle.md`, `0.16.0.md` COMPAT-03 |
| F17 | 증거로 확인하는 작업 흐름 | "다 했어요"가 아니라 확인된 완료 | 0.9.0(루프), 0.10.0(`verified-workflow`) | 0.10.0 구현→시험→수정 반복에 증거·재시도 상한, `multi-goal`·`team-execution` | 기본: 계획·증거·재시도 약속 없음. Hive: 완료 기준·증거·재시도 상한·종료 검증. 실행은 각 앱이 함 | 세 앱 어댑터, 0.10.0 일회용 수용 시험 통과 | `docs/facts/en/verified-workflow.md`, `0.10.0.md` VWF10-01 |
| F18 | 독립 검토(`judge`) | 만든 AI가 아닌 깨끗한 눈으로 검토 | 0.10.0(`adversarial-judge`·`judge-evidence`) | 0.16.0 `judge` 하나로 통합 | 기본: 없음. Hive: 깨끗한 맥락 검토 요청 준비, 서명된 판정 근거 확인 | 호스트 무관 검증 | `docs/decisions/ADR-0007-ed25519-judge-trust.md` |
| F19 | 이름으로 부르는 역할 9개 | 기억하기 쉬운 입구: "아테나, 계획 세워 줘" | 0.15.0 | 0.15.1 설명 개선 | 기본: Skill 이름을 외워야 함. Hive: 이름을 부를 때만 해당 Skill로 안내, 자동 연결 없음 | 세 앱에 설치, 실제 앱 선택 성공은 미검증 | `harness/gods.toml`, `0.15.0.md` SCOPE-03, `docs/architecture/god-ownership.md` |
| F20 | 글쓰기·정리 도우미 Skill | 자주 하는 일을 정해진 절차로 | 0.9.0~0.11.1 | 0.10.0 `humanize-kor`, 0.10.2 프롬프트 다듬기는 명시 요청 때만, 0.11.1 `amend-directive` | 기본: 없음. `prompt-refine`·`humanize-kor`·`quick-answer`·`research-best-practices`·`code-polish`·`ship`·`amend-directive`·`custom-subagent-create` | 선택한 앱 모두 설치, 실제 앱 안 표시 미증명 | `docs/skills.md` |
| F21 | 짧아진 Skill 목록·모든 앱에 같은 Skill | 고르기 쉽고 앱마다 같은 도구 | 0.16.0 | — | 비슷한 Skill 8개→3개(`knowledge-manage`·`run`·`judge`), 두 앱 이상이면 새 프로젝트 Skill을 모두에 같은 내용으로 작성 | 세 앱(Antigravity 프로젝트 Skill 경로는 미검증이라 만들지 않고 알림) | `0.16.0.md` SCOPE-06·16 |
| F22 | 커밋에 AI 공동 작성자 줄 없음 | 기록에 내 이름만 | 0.16.0 | — | 기본: `Co-Authored-By: …` 줄 자동 추가. Hive: 사용자 지침 기본값으로 제외, `hive setup --scope user --section review`로 변경 | 지침 텍스트(세 앱) | `0.16.0.md` SCOPE-17 |
| F23 | 역할별 모델·노력 설정 | 역할마다 맞는 모델 | 0.15.0 | — | `hive roster`, `hive roster check` | Codex·Claude, 미검증 Gemini 조합은 거부 | `0.15.0.md` SCOPE-01 |
| F24 | API 키 없음·내 컴퓨터의 텍스트 | 추가 비용·유출 걱정 없이 | 0.8.0 | 전 버전 유지 | 기본 앱의 구독 로그인 그대로, 모델 회사 API 호출 없음, 지식·설정은 Markdown·YAML·TOML | 전부 | `docs/releases/0.9.2-beta-newsletter.md`, `README.md` |

### 0.16.1에서 달라진 점(최신 vs 이전 0.16.0)

새 기능 없이 안정성 수정만. 주제: "지식 작업이 더 이상 막히지 않음".

1. 삭제·이동된 등록 프로젝트 폴더는 건너뛰고 다른 프로젝트 지식 기록·찾기는 계속(이전: 폴더 하나로 모든 지식 명령 실패).
2. 건너뛴 프로젝트는 등록 유지, 폴더가 돌아오면 자동 재연결.
3. 원본이 바뀐 결과 하나만 빼고 나머지 검색 결과는 반환(이전: 검색 전체 실패).
4. 아무것도 쓰기 전에 멈춘 지식 기록이 이후 명령을 막지 않음, `hive index rebuild`로 복구.
5. `Thumbs.db`·`desktop.ini` 같은 잡파일과 링크 무시(이전: 모든 명령 실패).
6. 충돌로 남은 세션 잠금은 5분 뒤 자동 정리.
7. 0.16.0과 이전 지원 버전에서 올려도 답변·지식·프로젝트 등록·파일 보존. 일부만 쓰인 기록·손상된 복구 기록은 일부러 계속 오류.
- 근거: `docs/releases/0.16.1.md` SCOPE-01~06, COMPAT-01·02. 갱신: `npm install -g aigent-hive@0.16.1` 뒤 `hive update`.

### 0.16.0에서 달라진 점(이전 0.15.3 대비)

자동 백업(F12), 요청마다 지식 전달(F5), Claude 사용량 연결(F9), 앱 화면과 같은 사용량 숫자·읽기 실패 시 계속(F8), 0.15.x 설치 인식, Skill 통합·모든 앱에 같은 Skill(F21), AI 공동 작성자 줄 없음(F22), Windows `--target .` 수정. 근거: `docs/releases/0.16.0.md`.

## 표시 금지

### 이름이 바뀌었거나 합쳐진 Skill(옛 이름 쓰지 않기)

| 옛 이름 | 현재 이름 | 바뀐 버전 |
|---|---|---|
| `hive-*` 전부(`hive-wiki`, `hive-update`, `hive-usage-guard` 등), `setup-hive`, `configure`, `answer`, `ai-slop-cleaner` | 짧은 이름 | 0.9.0 |
| `ralph-loop`, `iterative-execution`, `hive-loop-engineering`, `engineer-run` | `verified-workflow` | 0.10.0 |
| `package-review` → `judge-evidence` | `judge` | 0.10.0 → 0.16.0 |
| `knowledge-import` → `knowledge-scan` | `knowledge-capture` | 0.10.0 → 0.16.0 |
| `knowledge-maintain`, `knowledge-promote`, `knowledge-transfer` | `knowledge-manage` | 0.16.0 |
| `run-checkpoint`, `run-handoff`, `run-resume` | `run` | 0.16.0 |
| `adversarial-judge` | `judge` | 0.16.0 |
| `source-*` Skill | 폐기 | — |

근거: `harness/skills/retired-names.yml`, `docs/skills.md`, `docs/releases/0.16.0.md` COMPAT-03. Claude Code는 옛 `/aigent-hive:<옛 이름>`을 실행하지 않음.

### 없어진 명령·동작

- `hive wiki ...`: 0.9.0 안내문에만 있고 실제 명령은 없음. 실제는 `hive knowledge ...`.
- `hive route`, `hive prompt` → `hive advanced route`, `hive advanced prompt`(0.16.0). `max_panes` → `max_workers`.
- 불분명한 구현 요청을 자동으로 프롬프트로 바꾸고 승인 대기(0.9.0) → 0.10.2에서 없어짐. 프롬프트 다듬기는 명시 요청 때만.
- 사용량 소진 뒤 기록·Git·정리 계속하던 예외(0.13.2/0.14.0에서 제거).
- 사용량을 읽지 못할 때의 "회복 대기" Discord 알림(0.16.0 제거).
- tmux·OMX·OMC·외부 스케줄러 의존, 프로필별 추천 Skill 묶음(0.9.0 제거).
- Codex 내장 Skill의 사용자·프로젝트 중복 사본(0.11.1부터 플러그인으로 전달).

### 실험·진행 중·꺼짐(사이트 기능으로 보여 주지 않음)

- `hive msg`(AI 간 작업 전달 수신함)·흐름·결정 대기열·완료 Discord 알림: 0.16.0 **실험**, Codex 훅·작업자·교차 검토 실제 앱 미검증, Gemini 훅 미리보기만. 진행 중 기능 표시 금지 규칙에 따라 새 사이트에서 뺌.
- 자동 작업자 실행·오케스트레이션: 꺼짐, 이 버전에 켜는 방법 없음. `hive summon`은 미리보기만.
- Claude Stop → Codex → 결과 왕복, 전체 Graphify 지식 그래프, 점수 기반 개선, Hive 데스크톱 앱, 지시 보존 규칙 배포: 미구현·연구만.
- 실제 앱 근거 대기: Antigravity CLI 사용량 전달, 15초 사용량 감시와 앱 멈춤, 토큰 집계·예산, Claude 실제 구독 검증, Windows 게시자 서명.
- 취소: Notion 정본 저장소, Obsidian 플러그인, tmux 키 입력으로 앱 조종, `claude -p` 비대화형 호출, 0.9.0 발표 자료, Codex 이어 하기 잠금.
- 출시 안 된 버전: 0.11.2(초안), 0.13.2(시험판만).

### 주장 금지 문구

- Claude Code "검증됨". Codex가 0.16.1에서 실행 확인됨.
- Claude 데스크톱 앱 Code 탭에서 사용량 읽기. Antigravity 1.2 사용량 연동·Antigravity IDE 사용량.
- Windows 11 Codex 밖에서 작업 중 멈춤. 추가 요금 0 보장. 셸·MCP 쓰기 보호(파일 보호 훅은 파일 편집 도구만, 0.11.0 Windows Codex·Antigravity만 확인).
- 새 설치에서 자동 중지가 기본으로 켜짐(0.14.0부터 꺼짐).

### `v0.16.1` 뒤 개발 중(아직 정식 아님)

- 제거 미리보기 수정(`crates/hive-cli/src/user_install/uninstall*.rs`, 커밋 `9a1363b4`·`220c1163`·`7c725964`): 다음 버전 후보. 내용 파일이 생기기 전까지 표시 금지.
