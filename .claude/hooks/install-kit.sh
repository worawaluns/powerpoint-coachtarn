#!/bin/bash
# Install Diary Planner skills and agent from the repo kit into ~/.claude
set -e
KIT="${CLAUDE_PROJECT_DIR:-.}/diaryplanner-kit"
[ -d "$KIT" ] || exit 0
mkdir -p ~/.claude/skills ~/.claude/agents
cp -r "$KIT"/skills/* ~/.claude/skills/
cp "$KIT"/agents/*.md ~/.claude/agents/
