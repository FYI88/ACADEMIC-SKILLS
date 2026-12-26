<div align="center">

# Academic Skills
## Study & Revision Skills for AI Agents

**Illustrated revision sheets, worked solutions and exam practice — packaged as agent skills.**

![Skills](https://img.shields.io/badge/Skills-1-61DAFB?style=for-the-badge)
![Agents](https://img.shields.io/badge/Agents-Claude%20%7C%20Codex%20%7C%20OpenCode%20%7C%20Pi%20%7C%20Hermes-107c41?style=for-the-badge)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-3178C6?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Active-2ea44f?style=for-the-badge)

Created & Maintained by **FYI88**

</div>

---

## Skills

| Skill | What it does |
|---|---|
| [visualiseit](visualiseit/SKILL.md) | Turns course notes, TDs and professor corrections into concise illustrated LaTeX revision sheets, worked solutions and exam practice (French by default). |

## Install

Clone the repo and copy the skill folder into your agent's skills directory:

```bash
git clone https://github.com/FYI88/ACADEMIC-SKILLS.git
cp -r ACADEMIC-SKILLS/visualiseit ~/.agents/skills/
```

```powershell
git clone https://github.com/FYI88/ACADEMIC-SKILLS.git
Copy-Item -Recurse ACADEMIC-SKILLS\visualiseit "$env:USERPROFILE\.agents\skills\visualiseit"
```

Works with any agent that loads `SKILL.md` folders (Claude Code, Codex, OpenCode, Pi, Hermes).
