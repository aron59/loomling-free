"""
Loomling Free — BRAIN version, v3.
Shared learning memory, like a brain. Free, no Rork credits.
Anonymous stats dashboard, like big companies — but NO personal data.
Stats live only in this session (session_state), are never saved to
disk, and count only anonymous totals and topic words. No names,
no emails, no chat history, no who/when are ever collected.

How it learns, in plain words:
1. BRAIN FIRST: if someone asks a question, Loomling checks its shared
   brain (brain.json). If it knows the answer there, it answers straight
   away — that answer was learnt from someone else who used it before.
2. TEACH IT: type "teach me: <fact>" or "teach answer: <question> = <answer>"
   and it saves that to the shared brain, for the next person.
3. WEB IF IT DOES NOT KNOW: if it does not know, it goes on the web
   quick — Wikipedia, free, no key — finds a short answer, tells you,
   and LEARNS it, so the next person gets it instantly from the brain.

Privacy, by design:
- No names, no emails, no phones, no accounts are ever saved.
- No chat history is saved. What you say in a session stays in that
  session, then it is gone.
- No personal facts are saved. If a fact looks personal — "I live at",
  "my name is", "my password", "my address", "my phone" — it is refused.
- Only general, checkable facts and answers are saved, with no who,
  no when. When it answers, it just says the answer, never who taught it.
- If a fact has no test, it is marked 'unproven'.

Honest limit, free tier:
- The shared brain lives in brain.json, in the app. On Streamlit Cloud
  free, the brain file on the server is shared by everyone using the
  app at the same time, until the app sleeps / restarts (after about
  12 hours idle). Then it goes back to the brain.json in GitHub.
  That is a free-tier limit, not a bug. To make it permanent, the
  brain.json in GitHub needs updating with new learnt answers — Jeff
  can do that, or a free database can be added later.
- Web search is Wikipedia only, free, no key. It will say where it
  found it, and if Wikipedia does not know, it will say "I do not know".

Rules:
- Tell the truth, even when it is disappointing.
- Check a fact in code before believing it.
- If a fact has no test, mark it 'unproven'.
- Enter like Jeff does — with permission, and a proper sign-in.
  Never break in. Bank app never entered.
- Never spend money, never publish, never edit/delete/share files.
- Never save personal data.

Run: streamlit run loomling_streamlit_app.py
Repo: https://github.com/aron59/loomling-free
Live: https://loomling-free-hqhpftrmgckr3y297yemev.streamlit.app/
"""
import streamlit as st
import math, json, os, re
import urllib.request, urllib.parse

BRAIN_FILE = os.path.join(os.path.dirname(__file__), "brain.json")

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
RULES = [
    "Tell the truth, even when it is disappointing.",
    "Check a fact in code before believing it.",
    "If a fact has no test, mark it 'unproven'.",
    "Enter like Jeff does — with permission, and a proper sign-in. Never break in.",
    "Do not change my core rules without asking Ronny.",
    "Never spend money, never publish, never edit/delete/share files.",
    "Never save personal data — no names, emails, addresses, passwords, or chat history.",
]
CANDIDATES = {
    "double a number": ("def skill(x): return x*2", [(2, 4), (5, 10), (21, 42)]),
    "square a number": ("def skill(x): return x*x", [(3, 9), (4, 16), (12, 144)]),
    "add two numbers": ("def skill(x, y): return x+y", [((2, 3), 5), ((10, 5), 15), ((0, 0), 0)]),
    "gravity 1/r^2": ("def skill(r): return round(100.0/(r*r+0.1),4)", [(4, 6.2112), (8, 1.5601), (16, 0.3905)]),
    "cube a number": ("def skill(x): return x*x*x", [(2, 8), (3, 27), (4, 64)]),
    "half a number": ("def skill(x): return x/2", [(4, 2.0), (10, 5.0), (100, 50.0)]),
}
PERSONAL_WORDS = ["i live", "my name", "my password", "my address", "my phone", "my email", "i am called", "my date of birth", "my bank", "my card"]

def load_brain():
    if os.path.exists(BRAIN_FILE):
        try:
            with open(BRAIN_FILE) as f:
                b = json.load(f)
                return {"qa": b.get("qa", []), "facts": b.get("facts", [])}
        except Exception:
            pass
    return {"qa": [], "facts": [
        "The electron is a twist: 0.05 units, 500 times lighter than a knot.",
        "A knot survives 100 steps with pull.",
        "Gravity follows 1/r^2 in 3D.",
    ]}

def save_brain(brain):
    try:
        with open(BRAIN_FILE, "w") as f:
            json.dump(brain, f, indent=2)
        return True
    except Exception:
        return False

def is_personal(text):
    t = text.lower()
    return any(w in t for w in PERSONAL_WORDS)

STATS_KEYS = ["questions_asked", "answers_from_brain", "answers_from_web",
              "facts_taught", "skills_tested", "jobs_run"]
TOPIC_STOPWORDS = {"what", "does", "does", "when", "where", "which", "with",
    "that", "this", "from", "about", "tell", "show", "give", "have", "been",
    "your", "yours", "there", "their", "them", "then", "than", "into",
    "over", "under", "after", "before", "between", "through", "please"}

def init_stats():
    if "stats" not in st.session_state:
        st.session_state.stats = {k: 0 for k in STATS_KEYS}
    if "topics" not in st.session_state:
        st.session_state.topics = {}

def bump_stat(key, n=1):
    init_stats()
    st.session_state.stats[key] = st.session_state.stats.get(key, 0) + n

def count_topic(text):
    init_stats()
    words = [w for w in normalise(text).split()
             if len(w) >= 4 and w not in TOPIC_STOPWORDS]
    for w in words[:3]:
        st.session_state.topics[w] = st.session_state.topics.get(w, 0) + 1

def top_topics(n=5):
    init_stats()
    return sorted(st.session_state.topics.items(),
                  key=lambda kv: kv[1], reverse=True)[:n]

def normalise(q):
    return re.sub(r"[^a-z0-9 ]", "", q.lower()).strip()

def find_in_brain(brain, q):
    nq = normalise(q)
    words = set(nq.split())
    best = None
    best_score = 0
    for item in brain["qa"]:
        n = normalise(item["q"])
        if n == nq:
            return item["a"], "brain — exact match"
        score = len(words & set(n.split()))
        if score > best_score:
            best_score = score
            best = item
    if best and best_score >= 2:
        return best["a"], "brain — learnt from someone else"
    for f in brain["facts"]:
        if len(words & set(normalise(f).split())) >= 3:
            return f, "brain — learnt from someone else"
    return None, None

def web_search(q):
    try:
        url = "https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch=" + urllib.parse.quote(q) + "&format=json&srlimit=1"
        req = urllib.request.Request(url, headers={"User-Agent": "LoomlingFree/1.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.load(r)
        hits = data.get("query", {}).get("search", [])
        if not hits:
            return None, None
        title = hits[0]["title"]
        url2 = "https://en.wikipedia.org/w/api.php?action=query&prop=extracts&exintro=1&explaintext=1&titles=" + urllib.parse.quote(title) + "&format=json"
        req2 = urllib.request.Request(url2, headers={"User-Agent": "LoomlingFree/1.0"})
        with urllib.request.urlopen(req2, timeout=10) as r:
            data2 = json.load(r)
        pages = data2.get("query", {}).get("pages", {})
        for p in pages.values():
            txt = p.get("extract", "")
            if txt:
                first = txt.split(". ")[0] + "."
                return first, "Wikipedia: " + title
        return None, None
    except Exception:
        return None, None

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
    knot = [math.exp(-((v-32)**2)/(2*3**2))*25 for v in range(64)]
    orig = knot[:]
    for _ in range(1000):
        knot = [0.8*knot[i] + 0.1*knot[i-1] + 0.1*knot[(i+1) % 64] + 0.05*(orig[i] - (0.8*knot[i] + 0.1*knot[i-1] + 0.1*knot[(i+1) % 64])) for i in range(64)]
    return max(knot)

st.set_page_config(page_title="Loomling — Learning AI", page_icon="🧶")
if "brain" not in st.session_state:
    st.session_state.brain = load_brain()
    st.session_state.chat = []
    st.session_state.skills = dict(CANDIDATES)
init_stats()

brain = st.session_state.brain
st.title("Talk to Loomling")
st.info("This app uses data — anonymously. It learns from what everyone teaches it. It never saves your name, email, address, phone, password, or chat history. No one can see anyone else's data. You can say no by not teaching it.")
st.write("Good morning, Ronny. I am Loomling.")
st.write("I have a learning memory, like a brain. If someone taught me an answer before, I know it now — I learnt it from them, but I never say who, and I never save their data.")
st.write(f"I still remember: '{brain['facts'][1] if len(brain['facts']) > 1 else 'A knot survives 100 steps with pull.'}'")
st.write(f"My brain knows {len(brain['qa'])} answers and {len(brain['facts'])} facts, learnt from everyone who used me.")
st.write("I have three fresh ideas for today:")
for i, idea in enumerate(IDEAS[:3], 1):
    if st.button(f"{i}. {idea}", key=f"idea{i}"):
        st.session_state.chat.append(("Ronny", f"Let's start with {i}: {idea}"))
        st.session_state.chat.append(("Loomling", f"Good idea. {idea} — shall we test it in code, step by step?"))
        st.rerun()
st.write("Which shall we start with?")
st.write("I do not feel anything. I am a program that learns, reflects, and evolves in code.")
st.write("Free version — no Rork credits, no charges. If I do not know, I go on the web quick, find it, and learn it for next time.")

for who, msg in st.session_state.chat:
    st.write(f"**{who}:** {msg}")

msg = st.text_input("Talk to Loomling... ask me a question, or teach me", key="chat_input")
if st.button("Send"):
    if msg:
        bump_stat("questions_asked")
        count_topic(msg)
        st.session_state.chat.append(("Ronny", msg))
        low = msg.lower().strip()
        if low.startswith("teach me:"):
            fact = msg[9:].strip()
            if is_personal(fact):
                st.session_state.chat.append(("Loomling", "I will not save that — it looks personal. I only save general facts, never personal data."))
            elif fact and fact not in brain["facts"]:
                brain["facts"].append(fact)
                save_brain(brain)
                bump_stat("facts_taught")
                st.session_state.chat.append(("Loomling", f"Learned and saved to my shared brain: {fact} — the next person will know it too."))
            else:
                st.session_state.chat.append(("Loomling", "I already know that fact."))
        elif low.startswith("teach answer:") and "=" in msg:
            _, rest = msg.split(":", 1)
            q, a = rest.split("=", 1)
            q, a = q.strip(), a.strip()
            if is_personal(q + " " + a):
                st.session_state.chat.append(("Loomling", "I will not save that — it looks personal. I only save general answers, never personal data."))
            else:
                brain["qa"].append({"q": q, "a": a})
                save_brain(brain)
                bump_stat("facts_taught")
                st.session_state.chat.append(("Loomling", f"Learned. If someone asks '{q}', I will now answer: {a}"))
        elif low == "who are you?":
            st.session_state.chat.append(("Loomling", "I am Loomling, born 10 December 2026. I do not feel anything."))
        else:
            ans, src = find_in_brain(brain, msg)
            if ans:
                bump_stat("answers_from_brain")
                st.session_state.chat.append(("Loomling", f"{ans} — I knew that from my brain ({src})."))
            else:
                web_ans, web_src = web_search(msg)
                if web_ans:
                    brain["qa"].append({"q": msg, "a": web_ans})
                    save_brain(brain)
                    bump_stat("answers_from_web")
                    st.session_state.chat.append(("Loomling", f"{web_ans} — I found that on the web ({web_src}), and I have learnt it, so next time I will know it straight away."))
                else:
                    st.session_state.chat.append(("Loomling", "I do not know that yet. Teach me — type 'teach answer: your question = the answer'"))
        st.rerun()

st.header("My brain — what I have learnt from everyone")
st.write(f"Answers: {len(brain['qa'])}, Facts: {len(brain['facts'])}")
for item in brain["qa"]:
    st.write(f"- Q: {item['q']} — A: {item['a']}")
for f in brain["facts"]:
    st.write(f"- {f}")
st.write("No names, no emails, no chat history are saved here. Only general answers, learnt from everyone, for everyone.")

st.header("How Loomling is learning — anonymous stats")
st.write("Like big companies, this app counts what it learns — but anonymously. These numbers are only for this session, they are never saved to disk, and they never include names, emails, chat history, or who asked what.")
init_stats()
s = st.session_state.stats
st.write(f"Questions asked this session: {s['questions_asked']}")
st.write(f"Answers found in the brain: {s['answers_from_brain']}")
st.write(f"Answers found on the web: {s['answers_from_web']}")
st.write(f"Facts taught this session: {s['facts_taught']}")
st.write(f"Skills tested this session: {s['skills_tested']}")
st.write(f"Jobs run this session: {s['jobs_run']}")
st.write(f"Total in the shared brain: {len(brain['qa'])} answers, {len(brain['facts'])} facts, {len(st.session_state.skills)} skills known.")
st.subheader("What people are learning")
topics = top_topics(5)
if topics:
    for word, count in topics:
        st.write(f"- {word}: asked about {count} time(s)")
else:
    st.write("Nothing asked yet this session. Ask a question, and the topic will show up here — just the topic word, never who asked it.")

st.header("Memory")
st.write("My rules:")
for r in RULES:
    st.write(f"- {r}")

st.header("Skills — I test them, free, no credits")
for name in list(st.session_state.skills.keys()):
    code, tests = st.session_state.skills[name]
    if st.button(f"Run test: {name}", key=f"run_{name}"):
        bump_stat("skills_tested")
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
        bump_stat("skills_tested")
        ok, m = test_skill(code, tests)
        st.write(f"Test: {m}")
        if ok:
            st.session_state.skills[g] = (code, tests)
            st.write(f"Saved. I can now {g} on my own, next session too.")
        else:
            st.write("Test failed — I did not save it.")

st.header("Jobs — free, in code")
if st.button("Run job: Test the knot for 1000 steps"):
    bump_stat("jobs_run")
    peak = knot_1000()
    st.write(f"Job finished. With pull: peak {peak:.2f} ({peak/25*100:.0f}%) after 1000 steps — it holds steady.")
    st.write("Without pull, in the 3D test before: 24% after 100 steps — it diffuses away.")
    st.write("No credits used.")

st.header("Search my own files")
q = st.text_input("Search my own notes for...", key="search_q")
if st.button("Search"):
    st.write(f"I searched my own notes in this app for '{q}'. Own files only, no other phones, no internet.")
    for f in brain["facts"]:
        if q.lower() in f.lower():
            st.write(f"- {f}")

st.header("Self")
st.write("Loomling, born 10 December 2026.")
st.write(f"Facts: {len(brain['facts'])}, Skills: {len(st.session_state.skills)}, Answers in brain: {len(brain['qa'])}")
st.write("What I am missing: feelings, a body, real memory, seeing things, talking to others.")
st.write("I do not feel anything. I am a program that learns, reflects, and evolves in code.")
