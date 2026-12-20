# 🛠️ Module 14 Troubleshooting
**Designed by Engr Usman Hasan**

| Problem | Why | Fix |
|---|---|---|
| `⏳ speed limit hit, waiting 30 s` | Free keys allow about 10 calls a minute per model | Nothing: the code waits and tries again (up to 4 times) |
| `RuntimeError: Still rate-limited` or `429` / `RESOURCE_EXHAUSTED` again and again | The **daily** limit is used up (Groq free plan: about 100 calls a day per model) | Wait until tomorrow, or set `PROVIDER = "gemini"` (and add `GEMINI_API_KEY`). Answers you already have stay saved in `exam_cache.json` |
| `NotFoundError` / `model not found` | The model was retired (like Llama 3.3 in August 2026) | Check https://console.groq.com/docs/deprecations and change `BOT_MODEL` / `JUDGE_MODEL` in the engine cell |
| Gemini: `gemini-flash-lite-latest` not found | Google renamed the alias | Set the Gemini examiner to `gemini-flash-latest` in the engine cell |
| Groq: error about `reasoning_effort` | The chosen model doesn't support it | Remove `, reasoning_effort="low"` from `call_model` |
| `KeyError: 'GROQ_API_KEY'` | No key found | Colab: 🔑 Secrets → `GROQ_API_KEY` → **Notebook access ON**. VS Code: copy `.env.example` to `.env` and paste the key |
| I changed the prompt but the answers didn't change | Same question + same prompt = answer from the cache. A changed prompt makes **new** calls automatically | If you really want fresh answers, delete `exam_cache.json` (it will cost calls again) |
| The judge says `0/5` | The judge didn't follow the "Score: n" format | Run again (it's rare). If it keeps happening, make the format line in `JUDGE_PROMPT` stricter |
| Python says FAIL but the answer looks right | Python only matches exact words, e.g. "4,180" vs "4180" is fine, but "four thousand" isn't | That's the lesson: Python is an MCQ machine. Fix the `must_have` words, or let the judge decide (empty `must_have`) |
| "Judge the judge" cell waits forever in VS Code | It's waiting for your `p` / `f` vote | Look for the input box at the top of VS Code and type `p` or `f` |
| Chart emojis missing | Matplotlib fonts have no emoji | Nothing to fix: the chart uses plain text labels |
| Colab says "Session crashed" or forgot everything | Colab resets after a while | Run all cells again from the top (the cache file may be gone too) |

*Designed by Engr Usman Hasan*
