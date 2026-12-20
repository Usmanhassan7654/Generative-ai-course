# 📝 Module 14: Evaluating LLM Applications (Marhaba Cattle & Dairy Farm)

> Designed by **Engr Usman Hasan** · Bano Qabil Generative AI course

**"It looks fine" is not proof.** In this module the farm bot takes an **exam**. The bot is the student and you are the teacher. You make an exam paper with an answer key, the bot answers it, and three checkers mark it: 🐍 **Python** (numbers), 🧑‍⚖️ an **AI judge** (meaning) and 🙋 a **human** (who checks the judge). Then you re-run the same exam after every change.

| Class | Slides | Notebook | What happens |
|---|---|---|---|
| **Opening** | (Slide 4 of Day 1) | `Module14_Opening_Demo_Bot_Takes_an_Exam.ipynb` | The 🗣️ Chatterbox bot passes a vibe check, then fails a real exam (made-up prices). The 📒 Fact-sheet bot takes the same exam |
| **Day 1, Saturday (2 h)** | `Module_14_Day1_Saturday_Bot_Takes_an_Exam.pptx` | `Module14_Day1_Bot_Takes_an_Exam_*.ipynb` | Why evaluate · **hallucination, reliability, consistency** · the exam paper (4 question types) · **Python checker** · **AI judge** · consistency test · **judge the judge** (class vote) · report card chart |
| **Day 2, Sunday (2 h)** | `Module_14_Day2_Sunday_Grade_RAG_and_Agents.pptx` | `Module14_Day2_Grade_RAG_and_Agent_*.ipynb` | **RAG:** search hit rate + faithful answers + "play doctor" · **Agents:** answer + path + steps · **new-model check** (regression) · 👍👎 user feedback · **Boss: an exam for your own bot** |

**Syllabus:** Why evaluation matters (hallucination, reliability, consistency) · Building evaluation datasets and test cases · Automated and human evaluation approaches · Hands-on: build an evaluation suite for your RAG or agent system.

## 🎬 Start Saturday with the opening demo
Open `Module14_Opening_Demo_Bot_Takes_an_Exam.ipynb` (Colab or VS Code) and run the first four cells before class. In class, run **Show 1**, **Show 2** and **Show 3** on the projector.
Tip: run Show 2 and Show 3 once at home. Every answer is saved, so in class they play back instantly.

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

```bash
python farm_exam.py               # the 📒 Fact-sheet bot takes the exam (exam_paper.json)
python farm_exam.py chatterbox    # the 🗣️ Chatterbox bot
python farm_exam.py both          # both bots + report_card.csv (open it in Excel / Google Sheets)
```

Free keys: [Groq](https://console.groq.com/keys) · [Google AI Studio (Gemini)](https://aistudio.google.com/apikey). **Never commit `.env`.**
Each notebook has `PROVIDER = "groq"` at the top. Change it to `"gemini"` to use Gemini.

## ⏱️ Free-key limits (important for evaluation!)
An exam makes many calls. On Groq's free plan each model allows about **10 calls a minute and 100 calls a day**.
- The code **waits** a few seconds between calls, and retries if it gets a "too many requests" error.
- Every answer is saved in **`exam_cache.json`**. Running a cell again costs **zero** calls.
- The student and the examiner are **different models** (`gpt-oss-120b` answers, `gpt-oss-20b` judges), and each has its own daily limit.
- Rough cost (student + examiner): opening demo ≈ 27 + 24 calls · Day 1 notebook ≈ 37 + 26 · Day 2 notebook ≈ 45 + 50. Each stays under the daily limit, but not all three on the same day with one key (the cache helps when they share a folder). If a key runs out, switch to `PROVIDER = "gemini"`.

## Files
| File | What it is |
|---|---|
| `Module_14_Day1_Saturday_Bot_Takes_an_Exam.pptx` / `Module_14_Day2_Sunday_Grade_RAG_and_Agents.pptx` | The two decks, with speaker notes in Roman Urdu |
| `Module14_Opening_Demo_Bot_Takes_an_Exam.ipynb` | Teacher's opening demo: every question, answer and mark as a coloured box. One file for Colab and VS Code |
| `Module14_Day1_Bot_Takes_an_Exam_VSCode.ipynb` / `_Colab.ipynb` | Day 1 lab: two bots, vibe check, exam paper, Python checker, AI judge, consistency, judge the judge, report card. Every line commented |
| `Module14_Day2_Grade_RAG_and_Agent_VSCode.ipynb` / `_Colab.ipynb` | Day 2 lab: RAG search hit rate + faithfulness + diagnosis, agent answer + path + steps, new-model check, feedback, boss level. Every line commented |
| `farm_exam.py` | The whole Day 1 exam in one file, for the terminal. Saves `report_card.csv` |
| `exam_paper.json` | The farm exam paper: 12 questions (4 easy, 4 tricky, 2 outside, 2 cheating). Use it as a template |
| `EXAM_PAPER_CARD.md` | Printable slips for the Day 1 "Break the bot!" game |
| `HOMEWORK.md` | Saturday → Sunday homework and the final mini-project |
| `TROUBLESHOOTING.md` | Common errors and fixes |

## Models and versions
- Student: Groq `openai/gpt-oss-120b` · Examiner: Groq `openai/gpt-oss-20b`.
- With Gemini: student `gemini-flash-latest` · examiner `gemini-flash-lite-latest`.
- groq 1.7.0 · google-genai 3.9.0 · python-dotenv 1.2.4. **No framework needed:** the whole evaluation suite is plain Python, so students can see every step. (Tools like Ragas, DeepEval and promptfoo do the same thing.)
- Model names change. If you get `model not found` (or `NotFoundError`), check https://console.groq.com/docs/deprecations and change the model name in the engine cell.

The farm's prices, notes, stock and feedback are invented for teaching.

---
© Module 14 course material designed by **Engr Usman Hasan**.
