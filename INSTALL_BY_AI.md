# Install AI Heart on almost any AI

AI Heart is plain text + optional local Python. It does **not** train a model,
add permanent memory, or create real feelings. Compatibility = the platform can
read instructions/files, or you can paste text. Menus/quotas change: verify your
account screen and stay on free routes; never enter password/SMS/card in chat.

## 30-second universal install (works everywhere)
1. Open a new chat. 2. Paste `adapters/universal/COPY_PASTE_PROMPT.txt`.
3. Say your goal. The AI shows state/mode/dominant signals + first small step.
No file upload, account upgrade, or code execution required. State lasts only
for that chat unless the platform saves instructions/memory.

## Per-AI formats in this repo
| AI / tool | File to use | How |
|---|---|---|
| Claude | `adapters/claude/ai-heart/SKILL.md` | Settings/Capabilities: enable code execution if required, Customize > Skills > upload the `ai-heart` folder/zip if your account supports skills; else paste universal prompt. |
| ChatGPT | `adapters/chatgpt/PROJECT_INSTRUCTIONS.md` + `CUSTOM_INSTRUCTIONS.txt` | Create a Project, paste project instructions, add `skill/SKILL.md`, `docs/STUDIES.md`, `docs/EMOTIONS.md`, `docs/BRAIN.md`, `docs/ETHICS.md` within your plan file limit; short version fits custom instructions. |
| Gemini | `adapters/gemini/GEM_INSTRUCTIONS.md` | Create Gem/Skill if available on your account, paste instructions, attach SKILL/STUDIES; else paste universal prompt. |
| Muse | `adapters/muse/SKILL.md` | Install as a custom skill, or give this repo to Muse and ask it to implant `skill/SKILL.md`. |
| DeepSeek / Grok / Mistral / Qwen / Perplexity | universal prompt | Paste `COPY_PASTE_PROMPT.txt`; upload SKILL.md/STUDIES.md if files are supported; Perplexity: use a Space/collection if available. |
| Microsoft Copilot | `adapters/copilot/.github/muse-instructions.md` | Put at `.github/muse-instructions.md` in a repo for Copilot coding surfaces; consumer chat: paste universal prompt. |
| Cursor | `adapters/cursor/.cursor/rules/ai-heart.mdc` | Copy into project `.cursor/rules/`. |
| Windsurf | `adapters/windsurf/.windsurf/rules/ai-heart.md` | Copy into project `.windsurf/rules/`. |
| Continue | `adapters/continue/.continue/rules/ai-heart.md` | Copy into `.continue/rules/`. |
| Aider | `adapters/aider/CONVENTIONS.md` | `aider --read CONVENTIONS.md`. |
| Ollama / local models | `adapters/ollama/Modelfile` | Edit `FROM` to a model you already have, `ollama create ai-heart -f Modelfile`, `ollama run ai-heart`. Small models: keep one task per message. |
| Any API / agent framework | `adapters/api/system-message.json` | Send as the system message; optionally call local tools for persistent state. |
| No-code / grandma mode | `START_HERE.md` | Paste TAC prompt, say goal, then "score success verified" / "score error, lesson: ...". |

## Optional persistent state (free, local)
```bash
python3 tools/ai_heart.py feedback success --quality 0.9 --verified --effort 0.8
python3 tools/ai_brain.py demo
python3 -m unittest discover -s tests -v
```
Python stdlib only, offline, MIT. Without code execution the AI simulates a
compact state table; say so honestly.

## Studies used — where to read them
`docs/STUDIES.md` is the full bibliography with limits: reward prediction
error, wanting≠liking, pain-as-alarm, appraisal, constructed emotion,
circumplex, broaden-and-build, hedonic adaptation, self-determination,
goal gradient/open loops, implementation intentions, flow; spacing,
retrieval practice, interleaving, desirable difficulties, levels of
processing, dual coding, working-memory limits, episodic/semantic/
procedural memory, sleep consolidation, emotional memory, reconsolidation
versioning, source monitoring, calibration, cognitive load; Goodhart/
reward hacking, potential-based shaping, curiosity/noisy-TV, UCB, active
inference, global workspace, Reflexion, planning search, sycophancy,
affective-computing risks, consciousness-science limits.
`docs/SCIENCE.md`, `docs/EMOTIONS.md`, `docs/BRAIN.md`, `docs/ETHICS.md`
explain mechanisms, the 30 signals, architecture and guardrails.
Honest boundary: studies inspire control signals; none proves this software
feels anything.
