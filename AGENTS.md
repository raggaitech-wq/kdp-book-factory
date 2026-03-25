cat > AGENTS.md <<'EOF'
# AGENTS.md

This repo builds an internal KDP book generation system.

## First supported product
- self-reflection-journal-v1
- audience: adults
- trim: 8.5x11
- target pages: 100
- content level: medium

## Working rules
- Prefer deterministic code over clever abstractions.
- Keep schemas explicit and strongly typed.
- Do not mix rendering with content generation.
- Add tests for every major module.
- Keep the review dashboard simple and practical.
EOF