"""
streamlit_app.py  -  Module 13: the TEAM ROOM (watch a multi-agent team work, live)
===================================================================================
Designed by Engr Usman Hasan  (Bano Qabil Generative AI course)

THE FLOW
  you type a WhatsApp message -> farm_team.supervisor_team() (or help_desk() for the handoff)
  -> every delegation, tool step and answer appears as a chat bubble with the agent's own avatar

HOW TO RUN
  pip install -r requirements.txt
  copy .env.example to .env and paste a FREE key
  streamlit run streamlit_app.py
"""

# Streamlit builds the web page
import streamlit as st

# our team, built from scratch (same code as the Day 1 notebook)
import farm_team

# the browser tab's title and icon
st.set_page_config(page_title="Marhaba Farm Team Room", page_icon="👥")
# the big heading
st.title("👥 Marhaba Farm: Team Room")
# a small line under it
st.caption(f"A multi-agent team built from scratch · brain: {farm_team.PROVIDER} · Designed by Engr Usman Hasan")

# the left sidebar
with st.sidebar:
    # which pattern to run
    mode = st.radio("Pattern", ["🧑‍💼 Supervisor team", "📞 Handoff (front desk → complaints)"])
    # the team list
    st.header("The team")
    # every specialist with its tools
    for agent in [farm_team.inventory, farm_team.billing, farm_team.writer, farm_team.front_desk, farm_team.complaints]:
        # name in bold, tools below
        st.markdown(f"{agent['emoji']} **{agent['name']}**  \n🔧 {', '.join(agent['tools']) or 'no tools'}")
    # example messages
    st.header("💡 Try")
    # an order
    st.write("Clifton mein kal 25 litre doodh bhej dein. Kitne paise?")
    # a price question
    st.write("Desi ghee ka rate kya hai?")
    # a complaint (use the Handoff pattern)
    st.write("Kal ka doodh khatta tha, main naraz hoon!")

# the list of bubbles we collect while the team works
events = []


# REPLACE farm_team's printing: an agent's message becomes a bubble
def collect_say(agent, text):
    # remember who said what
    events.append((agent["emoji"], f"**{agent['name']}:** {text}"))


# REPLACE farm_team's printing: a worker's tool step becomes a small bubble
def collect_tool(agent, tool, tool_input, observation):
    # remember the tool step
    events.append(("🔧", f"*{agent['name']} uses* `{tool}({tool_input})` → {observation}"))


# plug our collectors into the team
farm_team.say = collect_say
# and the tool printer
farm_team.show_tool = collect_tool

# the text box at the bottom
message = st.chat_input("Type a customer's WhatsApp message...")
# when the user presses Enter
if message:
    # the customer's bubble
    with st.chat_message("user", avatar="🙋"):
        # the message
        st.markdown(message)
    # reset the call counter
    farm_team.LLM_CALLS["count"] = 0
    # a spinner while the team works
    with st.spinner("The team is working..."):
        # the chosen pattern
        if mode.startswith("🧑‍💼"):
            # supervisor + workers
            reply = farm_team.supervisor_team(message)
        # the handoff pattern
        else:
            # front desk, maybe handing over
            reply = farm_team.help_desk(message)
    # one bubble per event, with the agent's own avatar
    for avatar, text in events:
        # a chat bubble
        with st.chat_message("assistant", avatar=avatar):
            # the text
            st.markdown(text)
    # the final reply, highlighted
    st.success(f"💬 Reply to customer: {reply}")
    # the cost
    st.caption(f"📞 LLM calls for this message: {farm_team.LLM_CALLS['count']}")
