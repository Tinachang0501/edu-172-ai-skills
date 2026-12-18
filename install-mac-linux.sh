#!/usr/bin/env bash
# 一鍵將「172 款教育 AI 教師技能 (funfun-edu-gem-hub)」安裝至 Mac / Linux 所有 AI Agent 全域目錄
set -euo pipefail

REPO_URL="https://github.com/Tinachang0501/edu-172-ai-skills.git"
CENTRAL_DIR="$HOME/.agents/skills/funfun-edu-gem-hub"

echo "=========================================================="
echo "  172 款教育 AI 教師技能 (FunFun Edu Gem Hub) 全域安裝精靈"
echo "=========================================================="

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" 2>/dev/null && pwd || true)"
if [[ -n "$SCRIPT_DIR" && -f "$SCRIPT_DIR/SKILL.md" ]]; then
  SOURCE_DIR="$SCRIPT_DIR"
  echo "[1/2] 使用本地技能套件：$SOURCE_DIR"
else
  echo "[1/2] 從 GitHub 雲端下載最新 172 款教育 AI 技能..."
  if [[ -d "$CENTRAL_DIR/.git" ]]; then
    git -C "$CENTRAL_DIR" pull --ff-only
  else
    mkdir -p "$(dirname "$CENTRAL_DIR")"
    git clone "$REPO_URL" "$CENTRAL_DIR"
  fi
  SOURCE_DIR="$CENTRAL_DIR"
fi

TARGET_ROOTS=(
  "$HOME/.gemini/config/skills/funfun-edu-gem-hub"
  "$HOME/.gemini/antigravity/skills/funfun-edu-gem-hub"
  "$HOME/.claude/skills/funfun-edu-gem-hub"
  "$HOME/.agents/skills/funfun-edu-gem-hub"
  "$HOME/.codex/skills/funfun-edu-gem-hub"
  "$HOME/.config/opencode/skills/funfun-edu-gem-hub"
  "$HOME/.cursor/skills/funfun-edu-gem-hub"
)

echo "[2/2] 同步安裝至所有 AI 全域技能目錄..."
for TARGET in "${TARGET_ROOTS[@]}"; do
  if [[ -d "$TARGET" && "$(cd "$TARGET" && pwd)" == "$(cd "$SOURCE_DIR" && pwd)" ]]; then
    echo "  ✓ 已位於目標位置：$TARGET"
    continue
  fi
  mkdir -p "$TARGET"
  for ITEM in SKILL.md README.md LICENSE requirements.txt gems references scripts; do
    if [[ -e "$SOURCE_DIR/$ITEM" ]]; then
      cp -R "$SOURCE_DIR/$ITEM" "$TARGET/"
    fi
  done
  echo "  ✓ 已安裝：$TARGET"
done

echo ""
echo "🎉 安裝完成！現在在任何專案都能直接呼喚 172 款教育 AI 技能！"
echo "🌐 雲端圖鑑網頁：https://tinachang0501.github.io/edu-172-ai-skills/"
