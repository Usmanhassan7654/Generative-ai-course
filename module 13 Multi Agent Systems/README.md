# 👥 Module 13: Multi-Agent Systems (Marhaba Cattle & Dairy Farm)

> Designed by **Engr Usman Hasan** · Bano Qabil Generative AI course

**One agent is a worker. Multi-agent is a team.** In Module 12, Bilal became an agent. In Module 13 he becomes the manager of a team: specialist agents with ONE job and their OWN tools, a supervisor who delegates, a checker who catches mistakes, and a human who approves before anything is sent.

| Class | Slides | Notebook | What happens |
|---|---|---|---|
| **Opening** | (Slide 4 of Day 1) | `Module13_Opening_Demo_Watch_the_Team_Work.ipynb` | Run before the lesson: the class watches a supervisor team handle a WhatsApp order, then a handoff |
| **Day 1, Saturday (2 h)** | `Module_13_Day1_Saturday_Team_from_Scratch.pptx` | `Module13_Day1_Team_From_Scratch_*.ipynb` | Why a team (and when not) · roles · delegation · communication · **sequential, supervisor, reviewer loop, handoff**, all in plain Python · cost |
| **Day 2, Sunday (2 h)** | `Module_13_Day2_Sunday_Frameworks_Order_Desk.pptx` | **A:** `Module13_Day2_LangGraph_Order_Desk_*.ipynb` · **B:** `Module13_Day2B_CrewAI_Farm_Crew_*.ipynb` | Frameworks overview · LangGraph **subagents, router, parallel workers**, the **Farm Order Desk** (checker + human approval) · the **same team in CrewAI** (agents, tasks, sequential + hierarchical crews) · LangGraph vs CrewAI · team design · **your own team** (3 options) |

**Syllabus:** Multi-agent orchestration patterns (roles, delegation, communication) · Agent frameworks overview (LangChain/LangGraph and others) · Designing workflows with multiple specialized agents · Hands-on: build a multi-agent workflow for a defined task.

## 🎬 Start Saturday with the opening demo
Open `Module13_Opening_Demo_Watch_the_Team_Work.ipynb` (Colab or VS Code), run the first three cells before class, then run **Show 1** and **Show 2** on the projector.

## Run in Google Colab (no install, no GPU)
1. https://colab.research.google.com → **File → Upload notebook** → choose a `..._Colab.ipynb` file (or the opening demo).
2. 🔑 **Secrets** (left side) → **Add new secret** → `GROQ_API_KEY` (or `GEMINI_API_KEY`) → paste your free key → **Notebook access** ON.
3. Run the cells from top to bottom.

## Run in VS Code
```bash
python -m venv .venv
.venv\Scripts\activate            # Windows   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env            # macOS/Linux: cp .env.example .env   → paste your free key in .env
```
Open a `..._VSCode.ipynb` notebook, pick the `.venv` kernel and run the cells in order.

**CrewAI (Part B) needs its own environment** (it uses an older version of Google's library):
```bash
python -m venv .venv-crewai
.venv-crewai\Scripts\activate     # macOS/Linux: source .venv-crewai/bin/activate
pip install -r requirements-crewai.txt
```
Then pick the `.venv-crewai` kernel for `Module13_Day2B_CrewAI_Farm_Crew_VSCode.ipynb`. In Colab, just upload the notebook: it installs CrewAI itself.

```bash
python farm_team.py "Clifton mein kal 25 litre doodh bhej dein. Kitne paise?"   # the supervisor team in the terminal
streamlit run streamlit_app.py                                                  # the Team Room: every agent's message as a chat bubble
```

Free keys: [Groq](https://console.groq.com/keys) · [Google AI Studio (Gemini)](https://aistudio.google.com/apikey). **Never commit `.env`.**
Each notebook has `PROVIDER = "groq"` at the top. Change it to `"gemini"` to use Gemini.

## Files
| File | What it is |
|---|---|
| `Module_13_Day1_Saturday_Team_from_Scratch.pptx` / `Module_13_Day2_Sunday_Frameworks_Order_Desk.pptx` | The two decks, with speaker notes in Roman Urdu |
| `Module13_Opening_Demo_Watch_the_Team_Work.ipynb` | Teacher's opening demo: every agent as a coloured chat box. One file for Colab and VS Code |
| `Module13_Day1_Team_From_Scratch_VSCode.ipynb` / `_Colab.ipynb` | Day 1 lab: specialists, sequential, supervisor, reviewer loop, handoff, cost, hire a Sales agent. Every line commented |
| `Module13_Day2_LangGraph_Order_Desk_VSCode.ipynb` / `_Colab.ipynb` | Day 2 lab: subagents, router, the Farm Order Desk (parallel + checker + human), and 3 boss options. Every line commented |
| `Module13_Day2B_CrewAI_Farm_Crew_VSCode.ipynb` / `_Colab.ipynb` | Day 2 Part B: the same farm team in **CrewAI** (agents, tasks, sequential + hierarchical crews), LangGraph vs CrewAI, Sales agent, Option C as a crew. Every line commented |
| `requirements-crewai.txt` | The separate environment for the CrewAI notebook (VS Code) |
| `farm_team.py` | The Day 1 team in one file (used by the app) |
| `streamlit_app.py` | The Team Room: watch each agent work, live |
| `ROLE_CARDS.md` | Printable cards for the Day 1 "Human Multi-Agent" game |
| `TEAM_BLUEPRINT.md` | Printable design card for Day 2 |
| `HOMEWORK.md` | Saturday → Sunday homework and the final mini-project |
| `TROUBLESHOOTING.md` | Common errors and fixes |

## Models and versions
- Groq: `openai/gpt-oss-120b` · Gemini: `gemini-flash-latest` (always the newest Flash model).
- LangChain 1.6.0, LangGraph 1.3.2, CrewAI 1.15.52 (pinned in the requirements files and in the notebooks' install cells). CrewAI reaches Groq through LiteLLM (`groq/openai/gpt-oss-120b`) and Gemini directly (`gemini/gemini-flash-latest`).
- Model names change. If you get `model not found` (or `NotFoundError`), check https://console.groq.com/docs/deprecations and change the model name in the LLM helper / brain cell.

The farm's prices, stock and rules are invented for teaching.

---
© Module 13 course material designed by **Engr Usman Hasan**.
