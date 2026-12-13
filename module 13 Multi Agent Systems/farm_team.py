"""
farm_team.py  -  Module 13: the farm's multi-agent team, built FROM SCRATCH (no framework)
=========================================================================================
Designed by Engr Usman Hasan  (Bano Qabil Generative AI course)

The same code as the Day 1 notebook, in one file. streamlit_app.py imports it.

THE FLOW (supervisor pattern)
  customer message -> 🧑‍💼 Supervisor picks a worker + task -> worker runs its own ReAct loop with its OWN tools
  -> result goes on the whiteboard -> Supervisor picks the next worker ... -> FINISH -> the writer's reply

HOW TO RUN
  pip install -r requirements.txt
  copy .env.example to .env and paste a FREE key (GROQ_API_KEY or GEMINI_API_KEY)
  python farm_team.py "Clifton mein kal 25 litre doodh bhej dein. Kitne paise banenge?"
"""

# 'os' reads the API keys
import os
# 'sys' reads the question typed after the file name
import sys

# python-dotenv copies the keys from .env into the environment
from dotenv import load_dotenv

# read the .env file
load_dotenv()
# use Groq if a Groq key exists, otherwise Gemini (force one with PROVIDER=gemini in .env)
PROVIDER = os.getenv("PROVIDER") or ("groq" if os.getenv("GROQ_API_KEY") else "gemini")


# ===== THE LLM HELPER: one function that talks to Groq OR Gemini =====
# the model for each provider (change it here if a name is retired)
MODELS = {"groq": "openai/gpt-oss-120b", "gemini": "gemini-flash-latest"}
# a counter: how many times did our whole team call the LLM?
LLM_CALLS = {"count": 0}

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


# send a conversation to the LLM, get its reply text back
def ask_llm(messages, stop=None):
    # count this call
    LLM_CALLS["count"] += 1
    # ----- Groq -----
    if PROVIDER == "groq":
        # send the conversation (temperature 0 = no random answers)
        reply = client.chat.completions.create(model=MODELS["groq"], messages=messages, temperature=0)
        # the reply text
        text = reply.choices[0].message.content or ""
    # ----- Gemini -----
    else:
        # Gemini calls the assistant "model" and wants the system message separately
        contents = [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
                    # every message except the first (system) one
                    for m in messages[1:]]
        # send it with the same settings
        reply = client.models.generate_content(model=MODELS["gemini"], contents=contents,
                                               # system message + no randomness
                                               config={"system_instruction": messages[0]["content"], "temperature": 0})
        # the reply text
        text = reply.text or ""
    # STOP WORDS: cut the reply where a stop word starts (e.g. an "Observation:" the LLM invented)
    for word in stop or []:
        # keep only the part before it
        text = text.split(word)[0]
    # the clean text
    return text.strip()


# ===== THE FARM: data + tools (the same farm as Module 12) =====
# price of each product in rupees
PRICES = {"milk": 220, "yogurt": 250, "desi ghee": 2600}
# unit of each product
UNITS = {"milk": "litre", "yogurt": "kg", "desi ghee": "kg"}
# today's stock
STOCK = {"milk": 40, "yogurt": 12, "desi ghee": 3}
# delivery charge for each area we deliver to
AREAS = {"dha": 150, "clifton": 150, "gulshan": 150, "pechs": 150}
# the farm's rules
RULES = ["Delivery areas: DHA, Clifton, Gulshan and PECHS only.",
         # delivery charge
         "Delivery charge: Rs 150 per order. Free delivery when the bill is Rs 3000 or more.",
         # discount
         "Bulk discount: 5% off milk when a customer orders 20 litres or more.",
         # delivery time
         "Delivery time: every morning from 6 am to 9 am."]


# tool: price of a product
def get_price(product):
    """Price of ONE farm product. Input: product name (milk, yogurt or desi ghee)."""
    # clean the input ("  Milk " -> "milk")
    p = product.lower().strip()
    # answer (or say what we sell)
    return f"{p}: Rs {PRICES[p]} per {UNITS[p]}" if p in PRICES else f"We only sell: {', '.join(PRICES)}"


# tool: stock of a product
def check_stock(product):
    """How much of ONE product is in stock today. Input: product name."""
    # clean the input
    p = product.lower().strip()
    # answer (or say what we sell)
    return f"{p}: {STOCK[p]} {UNITS[p]} in stock" if p in STOCK else f"We only sell: {', '.join(STOCK)}"


# tool: maths (LLMs are bad at maths, Python isn't)
def calculator(expression):
    """Do maths. Input: numbers with + - * / ( ), e.g. 25 * 220 * 0.95"""
    # allow only plain maths characters (safety)
    if any(c not in "0123456789+-*/(). " for c in expression):
        # refuse anything else
        return "Error: only numbers and + - * / ( )"
    # try to calculate
    try:
        # the answer, rounded to 2 decimals
        return str(round(eval(expression), 2))
    # broken maths
    except Exception as e:
        # report it so the agent can try again
        return f"Error: {e}"


# tool: search the rules (a mini RAG)
def search_farm_rules(question):
    """Search the farm's rules: delivery areas, delivery charge, discounts, delivery time. Input: a short question."""
    # the question's longer words
    words = [w.strip("?.,!") for w in question.lower().split() if len(w) > 3]
    # give every rule a score: how many of the question's words it contains
    scored = sorted(((sum(w in r.lower() for w in words), r) for r in RULES), reverse=True)
    # keep the 2 best rules that matched at least one word
    found = [r for score, r in scored[:2] if score > 0]
    # join them, or say nothing was found
    return "\n".join(found) or "No rule found."


# tool: delivery charge for an area
def delivery_charge(area):
    """Does the farm deliver to an area, and the charge. Input: area name, e.g. Clifton."""
    # first word only, small letters ("DHA Phase 6" -> "dha")
    a = area.lower().strip().split()[0] if area.strip() else ""
    # answer
    return f"Yes, we deliver to {area}: Rs {AREAS[a]} (free if the bill is Rs 3000 or more)." if a in AREAS else f"Sorry, no delivery to {area}."


# tool: log a complaint (used by the Complaints agent)
COMPLAINTS = []


# save a complaint and give a ticket number
def log_complaint(details):
    """Save a customer complaint and get a ticket number. Input: a one-line summary of the problem."""
    # add it to the list
    COMPLAINTS.append(details)
    # ticket number = position in the list
    return f"Complaint saved. Ticket number: MF-{100 + len(COMPLAINTS)}"


# ===== ONE SPECIALIST AGENT = a name + a job + its OWN small toolbox =====
# 're' reads the LLM's Action lines
import re


# make an agent (just a dictionary: easy to read!)
def make_agent(name, emoji, job, tools):
    # name, picture, job description and the list of tool functions
    return {"name": name, "emoji": emoji, "job": job, "tools": {t.__name__: t for t in tools}}


# the agent's instructions: its job + ITS tools only + the ReAct format from Module 12
def agent_prompt(agent):
    # the tool menu (only this agent's tools)
    menu = "\n".join(f"- {n}: {f.__doc__}" for n, f in agent["tools"].items()) or "- (no tools: answer from the task text)"
    # the full instructions
    return f"""You are the {agent['name']} of Marhaba Cattle & Dairy Farm, Karachi.
Your ONLY job: {agent['job']}
Your tools:
{menu}

Reply in EXACTLY this format, then STOP and wait for the Observation:
Thought: what to do next
Action: one tool name
Action Input: the input

When you are done:
Thought: I am done
Final Answer: your result (short and clear)

Never guess numbers: use a tool. If you have no tools, go straight to Final Answer."""


# run ONE agent on ONE task (the Module 12 loop, now for any agent)
def run_agent(agent, task, max_steps=6, show=True):
    # instructions + the task
    messages = [{"role": "system", "content": agent_prompt(agent)}, {"role": "user", "content": task}]
    # the loop (with a seatbelt)
    for step in range(max_steps):
        # THINK
        reply = ask_llm(messages, stop=["Observation:"])
        # finished?
        if "Final Answer:" in reply:
            # the result
            return reply.split("Final Answer:")[-1].strip()
        # which tool, which input?
        action = re.search(r"Action:\s*(.+)", reply)
        # the input line
        action_input = re.search(r"Action Input:\s*(.+)", reply)
        # a tool this agent really has?
        if action and action_input and action.group(1).strip() in agent["tools"]:
            # tool name
            tool = action.group(1).strip()
            # tool input (without quotes)
            tool_input = action_input.group(1).strip().strip('"')
            # ACT: run it
            observation = agent["tools"][tool](tool_input)
            # show the worker's step
            if show:
                # print it (pushed to the right)
                show_tool(agent, tool, tool_input, observation)
        # a tool it does NOT have (agents can only use their own toolbox!)
        elif action:
            # tell it which tools it has
            observation = f"You don't have '{action.group(1).strip()}'. Your tools: {', '.join(agent['tools']) or 'none'}."
        # wrong format
        else:
            # remind it
            observation = "Use Thought / Action / Action Input, or Final Answer."
        # OBSERVE: add the reply and the result for the next loop
        messages += [{"role": "assistant", "content": reply}, {"role": "user", "content": f"Observation: {observation}"}]
    # the seatbelt stopped it
    return "(stopped: too many steps)"


# print one tool step of a worker, pushed to the right
def show_tool(agent, tool, tool_input, observation):
    # 🔧 tool(input) -> result
    print(f"      🔧 {tool}({tool_input}) → {observation}")


# print a message from an agent, like a team chat
def say(agent, text):
    # emoji + name + message
    print(f"{agent['emoji']} {agent['name']}: {text}")


# ===== THE TEAM: 5 specialists, each with ONE job and a SMALL toolbox =====
# reads the WhatsApp message and writes the order slip (no tools)
intake = make_agent("Intake agent", "📝", "Read the customer's message and write the order as three lines: product, quantity, area. Write 'unknown' if something is missing.", [])
# stock only
inventory = make_agent("Inventory agent", "📦", "Check if the products in the order are in stock.", [check_stock])
# money only
billing = make_agent("Billing agent", "🧾", "Work out the total bill: price x quantity, the bulk discount rule, and the delivery charge for the area.", [get_price, calculator, search_farm_rules, delivery_charge])
# writing only
writer = make_agent("Writer agent", "✍️", "Write a short, friendly WhatsApp reply in Roman Urdu using ONLY the facts you are given. Never change a number.", [])
# checking only
checker = make_agent("Checker agent", "✅", "Compare the reply with the facts. If every number and fact matches, answer exactly APPROVED. Otherwise answer FIX: and say what is wrong.", [])


# ===== PATTERN 1: SEQUENTIAL (an assembly line) =====
# each agent does its job and passes the ORDER SLIP (shared notes) to the next one
def sequential_team(message):
    # the shared order slip: everyone reads it, everyone adds to it
    slip = {"message": message}
    # the customer's message
    print("🙋 Customer:", message, "\n")
    # 1) Intake writes the order
    slip["order"] = run_agent(intake, f"Customer message: {message}")
    # show it
    say(intake, slip["order"])
    # 2) Inventory checks the stock for that order
    slip["stock"] = run_agent(inventory, f"Order:\n{slip['order']}")
    # show it
    say(inventory, slip["stock"])
    # 3) Billing works out the total
    slip["bill"] = run_agent(billing, f"Order:\n{slip['order']}")
    # show it
    say(billing, slip["bill"])
    # 4) Writer writes the reply from the slip
    slip["reply"] = run_agent(writer, f"Facts:\nOrder: {slip['order']}\nStock: {slip['stock']}\nBill: {slip['bill']}")
    # show it
    say(writer, slip["reply"])
    # give back the full slip
    return slip


# ===== PATTERN 2: SUPERVISOR (a manager + workers) =====
# the workers the supervisor can choose from
WORKERS = {"inventory": inventory, "billing": billing, "writer": writer}

# the supervisor's instructions: it never does the work, it only DELEGATES
SUPERVISOR_PROMPT = """You are the Supervisor of a farm order team. You never do the work yourself.
Your workers:
- inventory: checks stock
- billing: works out the bill (price, discount, delivery)
- writer: writes the final WhatsApp reply from the notes

Look at the customer message and the team notes so far. Choose who works next.
Reply in EXACTLY two lines:
Next: inventory, billing, writer or FINISH
Task: a short, clear task for that worker (with all the details it needs)

Choose FINISH only after the writer has written the reply."""


# run the whole team with a supervisor in charge
def supervisor_team(message, max_turns=6):
    # the team's shared notes (the whiteboard)
    notes = []
    # the supervisor's own card (for printing)
    boss = {"name": "Supervisor", "emoji": "🧑‍💼"}
    # the customer
    print("🙋 Customer:", message, "\n")
    # each turn = one delegation (with a seatbelt)
    for turn in range(1, max_turns + 1):
        # the supervisor reads the message + the whiteboard
        board = "\n".join(notes) or "(no notes yet)"
        # ask it who works next
        decision = ask_llm([{"role": "system", "content": SUPERVISOR_PROMPT},
                            # what it can see
                            {"role": "user", "content": f"Customer message: {message}\n\nTeam notes:\n{board}"}])
        # read "Next: ..." (default FINISH if it's missing)
        nxt = re.search(r"Next:\s*(\w+)", decision)
        # the worker's name, small letters
        who = nxt.group(1).lower() if nxt else "finish"
        # read "Task: ..."
        task = re.search(r"Task:\s*(.+)", decision, re.S)
        # the task text
        task = task.group(1).strip() if task else message
        # done?
        if who not in WORKERS:
            # the supervisor closes the job
            say(boss, "FINISH ✔")
            # stop delegating
            break
        # DELEGATE: show who gets which task
        say(boss, f"➡️ {who}: {task}")
        # the worker does the task (it also sees the whiteboard)
        result = run_agent(WORKERS[who], f"Task: {task}\n\nTeam notes so far:\n{board}")
        # show the worker's answer
        say(WORKERS[who], result)
        # COMMUNICATE: write it on the whiteboard
        notes.append(f"{who}: {result}")
    # the last writer note is the reply (if there is one)
    replies = [n for n in notes if n.startswith("writer:")]
    # give back the reply (or a polite message)
    return replies[-1][len("writer: "):] if replies else "Sorry, the team could not finish."


# ===== PATTERN 3: REVIEWER LOOP (write -> check -> fix -> check ...) =====
def reviewed_reply(facts, max_rounds=3):
    # no feedback yet
    feedback = ""
    # each round = one draft + one check
    for rnd in range(1, max_rounds + 1):
        # the writer drafts (and sees the checker's last feedback, if any)
        draft = run_agent(writer, f"Facts:\n{facts}\n\nChecker's feedback on your last draft: {feedback or 'none'}")
        # show the draft
        say(writer, f"(draft {rnd}) {draft}")
        # the checker compares the draft with the facts
        verdict = run_agent(checker, f"Facts:\n{facts}\n\nReply to check:\n{draft}")
        # show the verdict
        say(checker, verdict)
        # approved? we're done
        if verdict.upper().startswith("APPROVED"):
            # the approved reply
            return draft
        # not approved: keep the feedback for the next round
        feedback = verdict
    # out of rounds: send the last draft, but mark it for a human
    return draft + "  (⚠️ not approved: a human should check this)"


# ===== PATTERN 4: HANDOFF (transfer the customer, like a call centre) =====
# the front desk talks to customers about orders; it does NOT handle complaints
front_desk = make_agent("Front desk agent", "🙂", "Help customers with orders and questions. If the customer is COMPLAINING, do not answer: reply exactly 'Final Answer: HANDOFF complaints'.", [get_price, search_farm_rules])
# the complaints agent saves the complaint and says sorry
complaints = make_agent("Complaints agent", "🛠️", "The customer has a complaint. Save it with log_complaint, then say sorry and give the ticket number, in Roman Urdu.", [log_complaint])


# one customer message -> front desk, which may hand over to complaints
def help_desk(message):
    # the customer
    print("🙋 Customer:", message)
    # the front desk tries first
    answer = run_agent(front_desk, message)
    # did it hand the customer over?
    if "HANDOFF" in answer.upper():
        # show the transfer
        say(front_desk, "This is a complaint. Transferring you to the Complaints agent... 📞")
        # the complaints agent takes over the SAME message
        answer = run_agent(complaints, message)
        # the specialist answers
        say(complaints, answer)
    # no handoff: the front desk answers itself
    else:
        # show its answer
        say(front_desk, answer)
    # the answer the customer gets
    return answer


# ===== RUN FROM THE TERMINAL =====
# only runs with "python farm_team.py ...", not when another file imports us
if __name__ == "__main__":
    # the message typed after the file name, or a default one
    message = " ".join(sys.argv[1:]) or "Assalam o alaikum, Clifton mein kal 25 litre doodh bhej dein. Kitne paise banenge?"
    # run the supervisor team
    reply = supervisor_team(message)
    # the final reply and the cost
    print("\n💬 Reply:", reply, "\n📞 LLM calls:", LLM_CALLS["count"])

# ===== WHAT TO NOTICE =====
# - Every agent has ONE job and its OWN small toolbox.
# - The supervisor never does the work: it only chooses the next worker and writes its task.
# ===== YOUR TURN =====
# - Add a new worker with make_agent(), put it in WORKERS, and add one line about it to SUPERVISOR_PROMPT.
