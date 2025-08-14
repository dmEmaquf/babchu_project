#!/usr/bin/env bash
# app/scripts/99_collect_structure.sh
# ---------------------------------------------------------
# 프로젝트 구조/상태 리포트를 생성하여 루트 reports/ 에 저장합니다.
# - 출력: reports/backend_report_YYYYmmdd_HHMMSS.txt
# - REPORT_DIR 환경변수로 저장 경로 변경 가능(기본: 레포 루트의 reports/)
# - .env 값은 출력하지 않고 “키=” 형태로만 표시(민감정보 보호).

set -euo pipefail

# 현재 스크립트 위치: app/scripts/ → 레포 루트로 이동하려면 상위 2단계
cd "$(dirname "$0")/../.."

# 리포트 저장 디렉터리 결정 및 생성
REPORT_DIR="${REPORT_DIR:-reports}"
mkdir -p "$REPORT_DIR"

# 파일명
TS="$(date +%Y%m%d_%H%M%S)"
OUT="${REPORT_DIR}/backend_report_${TS}.txt"

# 유틸 존재 확인 헬퍼
have() { command -v "$1" >/dev/null 2>&1; }

{
  echo "== PWD =="; pwd

  echo; echo "== Git =="
  git rev-parse --is-inside-work-tree && git branch -vv
  git remote -v || true

  echo; echo "== Docker Compose services =="
  docker compose ps || true

  echo; echo "== Top-level sizes =="
  du -sh ./* 2>/dev/null | sort -h || true

  echo; echo "== Tree (depth 6; exclude noisy) =="
  if have tree; then
    # .git, __pycache__, *.pyc, node_modules, venv류, reports 제외
    tree -a -L 6 -I '.git|__pycache__|*.pyc|node_modules|.venv|venv|reports'
  else
    echo "[INFO] 'tree' 미설치 → find로 대체"
    find . -maxdepth 6 \
      -not -path './.git*' \
      -not -path '*/__pycache__*' \
      -not -path './reports/*' \
      -print | sed 's|[^/]*/|  |g; s|/|- |g'
  fi

  echo; echo "== Tracked/Untracked/Ignored (incl. .env) =="
  git status --ignored

  echo; echo "== Python files under app/ (sorted) =="
  find app -type f -name '*.py' | sort || true

  echo; echo "== app/main.py — include_router/경로 확인 =="
  grep -nE 'include_router|from .* import router' app/main.py || sed -n '1,160p' app/main.py

  echo; echo "== Routers — 파일명과 첫 줄(모듈 헤더) =="
  for f in $(find app/api/routers -maxdepth 1 -type f -name '*.py' 2>/dev/null | sort); do
    echo "# ${f}"
    head -n 2 "$f" || true
  done

  echo; echo "== Models — 파일명과 첫 줄 =="
  for f in $(find app/db/models -maxdepth 1 -type f -name '*.py' 2>/dev/null | sort); do
    echo "# ${f}"
    head -n 2 "$f" || true
  done

  echo; echo "== alembic.ini — script_location 라인 =="
  grep -n '^script_location' alembic.ini || true

  echo; echo "== alembic/env.py — target_metadata 후보 =="
  grep -nE 'target_metadata|declarative_base|Base' alembic/env.py || sed -n '1,140p' alembic/env.py

  echo; echo "== docker-compose.yml — uvicorn/working_dir 라인 =="
  grep -nE 'command:.*uvicorn|working_dir:' docker-compose.yml || sed -n '1,160p' docker-compose.yml

  echo; echo "== .env 키 목록(값 비공개) =="
  awk -F= '
    /^\s*#/ {next}
    NF>=1 && $1!="" {
      gsub(/^[ \t]+|[ \t]+$/, "", $1);
      if ($1!="") print $1"=";
    }
  ' .env 2>/dev/null || echo "(no .env)"
} > "$OUT"

echo "Saved -> $OUT"
