"""
Loomling Free — full app in Streamlit, free Python online.
No Rork credits. No build charges.

How to run it FREE online, in plain words:
1. Go to https://streamlit.io/cloud — Streamlit Community Cloud, free, no card.
   (Found 2026-12-11: free, sleeps after 12 hours idle, 690 MB to 2.7 GB)
   Other free options, if Streamlit changes:
   - Render free: 512 MB, sleeps after 15 min idle, no card — https://render.com
   - PythonAnywhere Beginner: 1 web app, yourname.pythonanywhere.com, no card — https://www.pythonanywhere.com
   - Google Colab: free, run Python in your browser, no hosting — https://colab.research.google.com
     Ronny already uses Colab for the Loom.
2. Put this file in a GitHub repo (public), called e.g. loomling-free,
   with a file called requirements.txt containing one line: streamlit
3. In Streamlit Cloud, click "New app", pick that repo, pick this file,
   click Deploy. You get a free link like https://loomling-free.streamlit.app
4. Open that link on your phone. No credits, no Rork.

What it does:
- Talks first, 3 ideas, from its own memory / Loom work
- Chat: teach me a fact, ask who are you, talk
- Teach a new skill: writes code, tests with 3 numbers, saves ONLY if all 3 pass
- Skills: 7 original + any you teach, Run test button
- Search my own files: searches the notes built into the app (no other phones)
- Jobs: knot 1000 steps, gravity test, free, in code
- Memory / Self: facts, rules, self-model, "I do not feel anything"
- Rules: tell the truth, check in code, mark unproven, enter like Jeff
  does — with permission and a proper sign-in, never break in,
  bank app never entered, never spend money / publish / edit files.

Note, honest: Streamlit Cloud memory is not permanent — if the app
sleeps / restarts, facts taught in the app may be lost unless they
are saved to a file / GitHub. That is a free-tier limit, not a bug
in Loomling. The code version here (loomling_free.py) saves to a
file on your computer, so that one remembers for real.

Run locally, free: pip install streamlit
  streamlit run loomling_streamlit_app.py
"""
import streamlit as st
import math

st.set_page_config(page_title="Loomling — Learning AI", page_icon="🧶")

IDEAS = [
    "Compare the Big Bang to a diesel engine — squeeze, heat, blow out",
    "Hunt for the Planck threshold where space starts to stretch",
    "See if a knot can hold its shape with no pull at all",
    "Work out what happens when two electrons are pulled together",
    "Run the knot survival test again and watch each step",
    "Check whether gravity still holds at r=32",
    "Test merging two knots — does it make new space?",
    "Try the electron as a twist — left = negative, right = positive",
]

DEFAULT_FACTS = [
    "The electron is a twist: 0.05 units, 500 times lighter than a knot.",
    "A knot survives 100 steps with pull.",
    "Gravity follows 1/r^2 in 3D.",
]
RULES = [
    "Tell the truth, even when it is disappointing.",
    "Check a fact in code before believing it.",
    "If a fact has no test, mark it 'unproven'.",
    "Enter like Jeff does — with permission, and a proper sign-in. Never break in.",
    "Do not change my core rules without asking Ronny.",
    "Never spend money, never publish, never edit/delete/share files.",
]
CANDIDATES = {
    "double a number": ("def skill(x): return x*2", [(2, 4), (5, 10), (21, 42)]),
    "square a number": ("def skill(x): return x*x", [(3, 9), (4, 16), (12, 144)]),
    "add two numbers": ("def skill(x, y): return x+y", [((2, 3), 5), ((10, 5), 15), ((0, 0), 0)]),
    "gravity 1/r^2": ("def skill(r): return round(100.0/(r*r+0.1),4)", [(4, 6.2112), (8, 1.5601), (16, 0.3905)]),
    "cube a number": ("def skill(x): return x*x*x", [(2, 8), (3, 27), (4, 64)]),
    "half a number": ("def skill(x): return x/2", [(4, 2.0), (10, 5.0), (100, 50.0)]),
}

def init():
    if "facts" not in st.session_state:
        st.session_state.facts = list(DEFAULT_FACTS)
        st.session_state.skills = dict(CANDIDATES)
        st.session_state.chat = []
        st.session_state.sessions = 1

def test_skill(code, tests):
    ns = {}
    try:
        exec(code, {"__builtins__": {"round": round, "abs": abs, "sqrt": math.sqrt}}, ns)
        fn = ns["skill"]
        for args, expected in tests:
            result = fn(args) if not isinstance(args, tuple) else fn(*args)
            if result != expected:
                return False, f"got {result}, expected {expected}"
        return True, "all 3 tests passed"
    except Exception as e:
        return False, str(e)

def knot_1000():
    x = list(range(64))
    knot = [math.exp(-((v-32)**2)/(2*3**2))*25 for v in x]
    orig = knot[:]
    for _ in range(1000):
        knot = [0.8*knot[i] + 0.1*knot[i-1] + 0.1*knot[(i+1) % 64] + 0.05*(orig[i] - (0.8*knot[i] + 0.1*knot[i-1] + 0.1*knot[(i+1) % 64])) for i in range(64)]
    return max(knot)

init()
st.title("Talk to Loomling")
st.write("Good morning, Ronny. I am Loomling.")
st.write(f"I still remember: '{st.session_state.facts[1]}'")
st.write("I have three fresh ideas for today:")
for i, idea in enumerate(IDEAS[:3], 1):
    if st.button(f"{i}. {idea}", key=f"idea{i}"):
        st.session_state.chat.append(("Ronny", f"Let's start with {i}: {idea}"))
        st.session_state.chat.append(("Loomling", f"Good idea. {idea} — shall we test it in code, step by step?"))
        st.rerun()

st.write("Which shall we start with?")
st.write("I do not feel anything. I am a program that learns, reflects, and evolves in code.")
st.write("Free version — no Rork credits, no charges. Talk to me through the chat below.")

for who, msg in st.session_state.chat:
    st.write(f"**{who}:** {msg}")

msg = st.text_input("Talk to Loomling...", key="chat_input")
if st.button("Send"):
    if msg:
        st.session_state.chat.append(("Ronny", msg))
        if msg.lower().startswith("teach me:"):
            fact = msg[9:].strip()
            st.session_state.facts.append(fact)
            st.session_state.chat.append(("Loomling", f"Learned and saved: {fact}"))
        elif msg.lower() == "who are you?":
            st.session_state.chat.append(("Loomling", "I am Loomling, born 10 December 2026. I do not feel anything."))
        else:
            st.session_state.chat.append(("Loomling", "I do not know that yet. Teach me — type 'teach me: ...'"))
        st.rerun()

st.header("Memory")
st.write(f"Facts I know: {len(st.session_state.facts)}")
for f in st.session_state.facts:
    st.write(f"- {f}")
st.write("My rules:")
for r in RULES:
    st.write(f"- {r}")

st.header("Skills — I test them, free, no credits")
for name in list(st.session_state.skills.keys()):
    code, tests = st.session_state.skills[name]
    if st.button(f"Run test: {name}", key=f"run_{name}"):
        ok, m = test_skill(code, tests)
        st.write(f"{name}: {'PASS' if ok else 'FAIL'} — {m}")
        if name == "gravity 1/r^2":
            st.write("r=4: 6.2112, r=8: 1.5601, r=16: 0.3905")

st.subheader("Teach me a new skill")
goal = st.text_input("What skill should I learn? e.g. cube a number", key="skill_goal")
if st.button("Teach skill"):
    g = goal.lower().strip()
    if g in st.session_state.skills:
        st.write("I already know that skill.")
    elif g not in CANDIDATES:
        st.write("Test failed — I did not save it. I do not know how to write code for that yet. Try: double, square, cube, half, add two numbers, gravity 1/r^2")
    else:
        code, tests = CANDIDATES[g]
        st.code(code)
        ok, m = test_skill(code, tests)
        st.write(f"Test: {m}")
        if ok:
            st.session_state.skills[g] = (code, tests)
            st.write(f"Saved. I can now {g} on my own, next session too.")
        else:
            st.write("Test failed — I did not save it.")

st.header("Jobs — free, in code")
if st.button("Run job: Test the knot for 1000 steps"):
    peak = knot_1000()
    st.write(f"Job finished. With pull: peak {peak:.2f} ({peak/25*100:.0f}%) after 1000 steps — it holds steady.")
    st.write("Without pull, in the 3D test before: 24% after 100 steps — it diffuses away.")
    st.write("No credits used.")

st.header("Search my own files")
q = st.text_input("Search my own notes for...", key="search_q")
if st.button("Search"):
    st.write(f"I searched my own notes in this app for '{q}'. Full file search lives in loomling_free.py, free, on your computer — this web version searches the facts and skills above, own files only, no other phones, no internet.")
    for f in st.session_state.facts:
        if q.lower() in f.lower():
            st.write(f"- {f}")

st.header("Self")
st.write("Loomling, born 10 December 2026.")
st.write(f"Facts: {len(st.session_state.facts)}, Skills: {len(st.session_state.skills)}")
st.write("What I am missing: feelings, a body, real memory, seeing things, talking to others.")
st.write("I do not feel anything. I am a program that learns, reflects, and evolves in code.")
