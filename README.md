# Ruling Agent Skill

Give your AI coding agent live access to **[Ruling](https://ruling.so)** — independent reviews, verified pricing, open-source licenses, deprecation status, and side-by-side comparisons for 120+ AI agents.

Works with Claude Code, Cursor / Grok Build, Codex CLI, Gemini CLI, OpenCode, OpenClaw, and any agent that supports the `SKILL.md` standard.

## Install

### Via `skills.sh` (recommended)

```bash
npx skills add sohaibt/ruling-skill
```

### Optional: connect the Ruling MCP server directly

The skill works out of the box over HTTPS, and pairs cleanly with Ruling's read-only remote MCP server (`so.ruling/ruling`, no API key required):

```bash
claude mcp add --transport http ruling https://ruling.so/mcp
```

## What your agent can answer

- *"Compare Claude Code vs Codex CLI pricing and workflow fit using Ruling"*
- *"Find open-source coding agents with an MIT or Apache-2.0 license"*
- *"What are the best alternatives to Clay or Replit Agent?"*
- *"Is Windsurf or Amazon Q Developer still active, and what replaced them?"*

## Tools & endpoints used

- **MCP server:** `https://ruling.so/mcp` (`search_agents`, `get_agent`, `compare_agents`) — read-only, no authentication required
- **Agent overview:** https://ruling.so/llms.txt
- **MCP docs:** https://ruling.so/about#mcp
- **Open-source coding agents:** https://ruling.so/categories/coding-agents/open-source

## License

MIT
