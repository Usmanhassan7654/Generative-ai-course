# 🔧 Troubleshooting (Module 13)

> Module 13 · Designed by **Engr Usman Hasan**

| Problem | Fix |
|---|---|
| Key not found (VS Code) | Copy `.env.example` to `.env` in this folder, paste the key after `=` (no spaces, no quotes), restart the kernel |
| Key not found (Colab) | 🔑 Secrets: the name must be exactly `GROQ_API_KEY` or `GEMINI_API_KEY`, and **Notebook access** must be ON |
| `NotFoundError` / `model not found` / `model_decommissioned` | The provider retired the model. Check https://console.groq.com/docs/deprecations and change the model name in the LLM helper (Day 1, demo) or the brain cell (Day 2) |
| `429` / rate limit | Teams make MANY LLM calls. Wait 1 minute, run fewer cells at once, or switch `PROVIDER` |
| Supervisor keeps choosing the same worker | Normal sometimes. `max_turns` stops it. Make the worker's answer clearer, or the task in the supervisor's prompt |
| A worker says "You don't have 'calculator'" | That agent doesn't own that tool (on purpose!). Give the task to the right agent, or add the tool to its `make_agent` list |
| Checker never says APPROVED | It stops after 3 drafts. Make the Writer's job stricter ("never change a number"), or the Checker's rules clearer |
| Day 2: `GraphRecursionError` | The graph needed more steps than allowed. Check the reviewer loop's limit (`drafts >= 3`) |
| Day 2: graph picture doesn't show | Drawing needs internet. The notebook prints the graph as text instead, which is fine |
| Day 2: `input()` box doesn't appear | Look for a small box under the cell (VS Code: top of the window). Type `yes` or `no` + Enter |
| Answers differ from the teacher's | Normal! Agents decide their own steps. Compare the **steps**, not the exact words |
| CrewAI: `RuntimeError: Agent execution was invoked synchronously from within a running event loop` | In a notebook use `await crew.kickoff_async(inputs=...)`, not `crew.kickoff(...)` (`kickoff` is for normal .py files) |
| CrewAI install breaks the other notebooks (VS Code) | CrewAI needs an older Google library. Use a separate `.venv-crewai` with `requirements-crewai.txt` (see README) |
| CrewAI: `LLM Provider NOT provided` / model errors | The model name must start with the provider: `groq/openai/gpt-oss-120b` or `gemini/gemini-flash-latest` |
| CrewAI asks about "traces" or sends telemetry | The key cell switches these off (`CREWAI_TRACING_ENABLED=false`). Run it first |
| `ModuleNotFoundError` | Run the install cell (Colab) or `pip install -r requirements.txt` (VS Code), then restart the kernel |
