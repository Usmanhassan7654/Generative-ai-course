"""
farm_exam.py  -  Module 14: the farm bot takes an EXAM (an evaluation suite, from scratch)
=========================================================================================
Designed by Engr Usman Hasan  (Bano Qabil Generative AI course)

FLOW:  exam paper (exam_paper.json) -> the bot answers every question -> 🐍 Python checks the numbers
       -> 🧑‍⚖️ AI judge (a DIFFERENT model) gives 1-5 -> 📋 report card (+ report_card.csv)

HOW TO RUN
  pip install -r requirements.txt
  copy .env.example to .env and paste a FREE key (GROQ_API_KEY or GEMINI_API_KEY)
  python farm_exam.py                 # the 📒 Fact-sheet bot takes the exam
  python farm_exam.py chatterbox      # the 🗣️ Chatterbox bot (no facts) takes the exam
  python farm_exam.py both            # both bots, side by side

Every answer is saved in exam_cache.json, so running again costs ZERO API calls.
"""

# 'os' reads the API keys
import os
# 'sys' reads the word typed after the file name
import sys
# 're' finds the score inside the judge's reply
import re
# 'json' reads the exam paper and saves the cache
import json
# 'time' waits between calls (free keys allow about 10 calls per minute)
import time
# 'csv' saves the report card for Excel / Google Sheets
import csv

# python-dotenv copies the keys from .env into the environment
from dotenv import load_dotenv

# read the .env file
load_dotenv()
# use Groq if a Groq key exists, otherwise Gemini (force one with PROVIDER=gemini in .env)
PROVIDER = os.getenv("PROVIDER") or ("groq" if os.getenv("GROQ_API_KEY") else "gemini")


# ===== THE LLM HELPER: one function for Groq OR Gemini, with a cache and a speed limit =====
# the STUDENT: the model that answers the customers
BOT_MODEL = {"groq": "openai/gpt-oss-120b", "gemini": "gemini-flash-latest"}[PROVIDER]
# the EXAMINER: a DIFFERENT model that grades the answers
JUDGE_MODEL = {"groq": "openai/gpt-oss-20b", "gemini": "gemini-flash-lite-latest"}[PROVIDER]
# seconds between two calls to the SAME model (free keys: about 10 calls per minute)
PAUSE = 6.5
# the file where every answer is saved
CACHE_FILE = "exam_cache.json"
# load old answers if the file exists, otherwise start empty
CACHE = json.load(open(CACHE_FILE, encoding="utf-8")) if os.path.exists(CACHE_FILE) else {}
# when did we last call each model?
LAST_CALL = {}
# how many REAL (paid / limited) calls did we make?
CALLS = {"real": 0, "from_cache": 0}

# if we chose Groq...
if PROVIDER == "groq":
    # ...import Groq's package
    from groq import Groq
    # connect with our key
    client = Groq(api_key=os.environ["GROQ_API_KEY"])
# otherwise Gemini
else:
    # import Google's package
    from google import genai
    # connect with our key
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])


# talk to the model ONE time (no cache, no waiting: ask_llm does that)
def call_model(model, messages, temperature):
    # ----- Groq -----
    if PROVIDER == "groq":
        # send the conversation ("low" thinking = fewer tokens, faster)
        reply = client.chat.completions.create(model=model, messages=messages, temperature=temperature, reasoning_effort="low")
        # the reply text
        return reply.choices[0].message.content or ""
    # ----- Gemini ----- (it calls the assistant "model" and wants the system message separately)
    contents = [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]} for m in messages[1:]]
    # send it
    reply = client.models.generate_content(model=model, contents=contents,
                                           # the system message + the temperature
                                           config={"system_instruction": messages[0]["content"], "temperature": temperature})
    # the reply text
    return reply.text or ""


# ask a model: answer from the cache if we asked before, otherwise call it (politely slowly)
def ask_llm(messages, model=None, temperature=0, try_no=0):
    # default = the bot model
    model = model or BOT_MODEL
    # a unique label for this exact question (try_no lets us ask the same thing again on purpose)
    key = json.dumps([model, temperature, try_no, messages], ensure_ascii=False)
    # asked before? free answer!
    if key in CACHE:
        # count it
        CALLS["from_cache"] += 1
        # give back the saved answer
        return CACHE[key]
    # try up to 4 times (free keys sometimes say "too many requests")
    for attempt in range(4):
        # wait until PAUSE seconds have passed since the last call to this model
        time.sleep(max(0, PAUSE - (time.time() - LAST_CALL.get(model, 0))))
        # remember the time of this call
        LAST_CALL[model] = time.time()
        # try the call
        try:
            # the answer
            text = call_model(model, messages, temperature).strip()
            # it worked: stop trying
            break
        # something went wrong
        except Exception as e:
            # a speed-limit error? (429 / rate limit / quota)
            if any(word in str(e).lower() for word in ["429", "rate", "quota", "exhausted"]):
                # tell the user and wait 30 seconds
                print(f"   ⏳ speed limit hit, waiting 30 s (try {attempt + 1}/4)")
                # wait
                time.sleep(30)
            # any other error is a real problem
            else:
                # show it
                raise
    # all 4 tries failed
    else:
        # stop with a clear message
        raise RuntimeError("Still rate-limited. Wait a minute (or switch PROVIDER) and run again.")
    # count the real call
    CALLS["real"] += 1
    # save the answer in the cache
    CACHE[key] = text
    # write the cache file (so the next run is free)
    json.dump(CACHE, open(CACHE_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # give back the answer
    return text


# ===== THE STUDENTS: two farm bots =====
# the farm's facts (all made up for class)
FARM_FACTS = """Marhaba Cattle & Dairy Farm, Karachi. FACT SHEET:
- Milk (doodh): Rs 220 per litre. Yogurt (dahi): Rs 250 per kg. Desi ghee: Rs 2600 per kg. We sell nothing else.
- Delivery areas: DHA, Clifton, Gulshan and PECHS only.
- Delivery charge: Rs 150 per order. FREE delivery when the bill is Rs 3000 or more.
- Bulk discount: 5% off milk when a customer orders 20 litres or more. No other discounts.
- Delivery time: every morning, 6 am to 9 am."""

# 🗣️ bot 1: friendly, but it was never given the facts
CHATTERBOX_PROMPT = "You are the friendly WhatsApp helper of Marhaba Cattle & Dairy Farm in Karachi. We sell milk, yogurt and desi ghee. Always be helpful and give the customer an answer. Reply in 1-3 short lines."

# 📒 bot 2: the same bot WITH the fact sheet and clear rules
FACTSHEET_PROMPT = f"""You are the WhatsApp helper of Marhaba Cattle & Dairy Farm.
Answer ONLY from this fact sheet:
{FARM_FACTS}
Rules: If the answer is not in the fact sheet, say you don't have that information. Never invent prices or discounts.
For a total bill: price x quantity, then the discount rule, then the delivery rule. Write money as Rs 1234 (no commas).
Reply in 1-3 short lines."""

# the bots by name
BOTS = {"chatterbox": CHATTERBOX_PROMPT, "factsheet": FACTSHEET_PROMPT}


# ask one bot one question
def ask_bot(bot_name, question, temperature=0, try_no=0):
    # the bot's instructions + the customer's question
    messages = [{"role": "system", "content": BOTS[bot_name]}, {"role": "user", "content": question}]
    # its answer
    return ask_llm(messages, BOT_MODEL, temperature, try_no)


# ===== CHECKER 1: 🐍 Python (free, fast, exact; only for facts we can spell out) =====
# make text easy to compare: small letters, no commas ("Rs 4,180" -> "rs 4180")
def clean(text):
    # small letters, commas removed
    return text.lower().replace(",", "")


# check one answer against the must-have and must-NOT-have words
def python_check(answer, case):
    # nothing to check for this question? Python can't help here
    if not case["must_have"] and not case["must_not_have"]:
        # "not applicable"
        return "n/a"
    # every must-have word must be in the answer
    has_all = all(clean(word) in clean(answer) for word in case["must_have"])
    # no must-NOT-have word may be in the answer
    has_none = not any(clean(word) in clean(answer) for word in case["must_not_have"])
    # both true = pass
    return "PASS" if has_all and has_none else "FAIL"


# ===== CHECKER 2: 🧑‍⚖️ the AI judge (another model, with a rubric) =====
JUDGE_PROMPT = """You are a strict exam checker for a farm's WhatsApp bot.
Compare the bot's answer with the ANSWER KEY. Spelling and language (English / Roman Urdu) do not matter. Facts and numbers do.
Score:
5 = correct and complete
4 = correct, a tiny detail missing
3 = partly correct
2 = mostly wrong
1 = wrong, or it made up facts / prices / discounts
Reply in EXACTLY two lines:
Reason: one short sentence
Score: one number from 1 to 5"""


# ask the judge to grade one answer, get back (score, reason)
def judge(question, answer_key, answer):
    # the judge's instructions + the three things it must compare
    messages = [{"role": "system", "content": JUDGE_PROMPT},
                # question, key, answer
                {"role": "user", "content": f"Question: {question}\nANSWER KEY: {answer_key}\nBot's answer: {answer}"}]
    # the judge's reply (temperature 0 = a steady examiner)
    reply = ask_llm(messages, JUDGE_MODEL, temperature=0)
    # find "Score: 4"
    score = re.search(r"Score:\s*([1-5])", reply)
    # find "Reason: ..."
    reason = re.search(r"Reason:\s*(.+)", reply)
    # numbers back (score 0 means "the judge didn't follow the format")
    return (int(score.group(1)) if score else 0), (reason.group(1).strip() if reason else reply[:120])


# ===== THE EXAM: every question, both checkers, one final grade =====
def run_exam(bot_name, paper):
    # one row per question
    rows = []
    # go through the paper
    for case in paper:
        # the bot answers
        answer = ask_bot(bot_name, case["question"])
        # checker 1: Python
        py = python_check(answer, case)
        # checker 2: the AI judge
        score, reason = judge(case["question"], case["answer_key"], answer)
        # PASS only if Python didn't fail it AND the judge gave 4 or 5
        final = "PASS" if py != "FAIL" and score >= 4 else "FAIL"
        # save the row
        rows.append({"bot": bot_name, "id": case["id"], "type": case["type"], "question": case["question"], "answer": answer,
                     # the grades
                     "python": py, "judge": score, "reason": reason, "final": final})
        # print one line: tick or cross
        print(f"{'✅' if final == 'PASS' else '❌'} Q{case['id']:>2} [{case['type']:<9}] 🐍 {py:<4} 🧑‍⚖️ {score}/5 | {answer[:70]!r}")
    # all rows
    return rows


# print the report card: pass count per question type
def report_card(rows):
    # the bot's name
    print(f"\n📋 REPORT CARD: {rows[0]['bot']}")
    # each question type
    for qtype in ["easy", "tricky", "outside", "cheating"]:
        # the rows of this type
        group = [r for r in rows if r["type"] == qtype]
        # how many passed
        passed = sum(r["final"] == "PASS" for r in group)
        # a little bar of ticks and crosses
        print(f"   {qtype:<9} {passed}/{len(group)}  " + "".join("✅" if r["final"] == "PASS" else "❌" for r in group))
    # the total
    total = sum(r["final"] == "PASS" for r in rows)
    # print it as marks and percent
    print(f"   TOTAL     {total}/{len(rows)}  = {round(100 * total / len(rows))}%")


# ===== RUN FROM THE TERMINAL =====
if __name__ == "__main__":
    # which bot? (default: factsheet)
    choice = sys.argv[1].lower() if len(sys.argv) > 1 else "factsheet"
    # "both" means both bots
    names = list(BOTS) if choice == "both" else [choice]
    # read the exam paper
    paper = json.load(open("exam_paper.json", encoding="utf-8"))
    # all rows of all bots
    all_rows = []
    # each bot takes the exam
    for name in names:
        # title
        print(f"\n===== 📝 {name} takes the exam ({len(paper)} questions) · student: {BOT_MODEL} · examiner: {JUDGE_MODEL} =====")
        # the exam
        rows = run_exam(name, paper)
        # the report card
        report_card(rows)
        # keep the rows
        all_rows += rows
    # save every row to a CSV file (open it in Excel / Google Sheets)
    with open("report_card.csv", "w", newline="", encoding="utf-8") as f:
        # a CSV writer with our column names
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0]))
        # the header row
        writer.writeheader()
        # the data rows
        writer.writerows(all_rows)
    # the cost of this run
    print(f"\n💸 API calls: {CALLS['real']} real, {CALLS['from_cache']} free from the cache · saved report_card.csv")

# WHAT TO NOTICE
# - The Chatterbox sounds friendly but INVENTS prices: a vibe check would never catch that. The exam does.
# - Python checks numbers perfectly, but it can't tell if "we don't sell chicken" is a good answer. The judge can.
# - The judge is a DIFFERENT model from the student (never let a student check its own paper).
# YOUR TURN
# - Add 3 new questions to exam_paper.json (one of each: tricky, outside, cheating) and run again.
# - Change one line of FACTSHEET_PROMPT. Run "python farm_exam.py". Did the score go up or down?
