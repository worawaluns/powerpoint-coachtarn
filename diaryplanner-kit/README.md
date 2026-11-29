# Diary Planner content kit

Skills, agent, and planner source files carried over between Claude sessions.

Install in a new session:

    mkdir -p ~/.claude/skills ~/.claude/agents
    cp -r diaryplanner-kit/skills/* ~/.claude/skills/
    cp diaryplanner-kit/agents/*.md ~/.claude/agents/

- work/            planner build (build_liked.py, cal-template.html, build_all_months.sh) and post JSON/prompt files
- work/dec/        December 2026 posts (post-content-dec-*.json, extras-pending-dec-*.json, mj-dec-*.md)
- work/months/     other months
