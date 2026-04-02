"""
app.py
------
Streamlit front-end for the Family Bridge: A Communication Discovery Tool.

Flow:
  Step 0 — Welcome screen
  Step 1 — Who is this about? (relationship type)
  Step 2 — Five conversational questions (one per theoretical framework)
  Step 3 — Dear Abby diagnostic response

Run with:
    streamlit run app.py
"""

import os
import json
import streamlit as st
from abby_engine import get_abby_response, RELATIONSHIP_MAP, RELATIONSHIP_LABELS

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="The Family Bridge",
    page_icon="🌉",
    layout="centered",   # centred keeps content readable and uncluttered
)

# ---------------------------------------------------------------------------
# File helpers
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CHAPTER_FILES = {
    "Overview — Core Frameworks":   "aging_communication_logic.md.txt",
    "Chapter 3 — Stereotypes":      "chapter3_stereotypes.md.txt",
    "Chapter 4 — Identity & CAT":   "chapter4_identity.md.txt",
    "Chapter 5 — Peers (Intra)":    "chapter5_peers.md.txt",
    "Chapter 6 — Family (Inter)":   "chapter6_family.md.txt",
    "Chapter 7 — Enhancement":      "chapter7_enhancement.md.txt",
}


def load_chapter(filename: str) -> str:
    path = os.path.join(BASE_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _relevant_chapters(detected_theories: list[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    ts = " ".join(detected_theories).lower()
    if any(t in ts for t in ["cpa", "elderspeak", "cem", "accommodation"]):
        result["Chapter 7 — Communication Enhancement (CPA & CEM)"] = "chapter7_enhancement.md.txt"
    if any(t in ts for t in ["cat", "convergence", "identity"]):
        result["Chapter 4 — Language & Social Identity (CAT)"] = "chapter4_identity.md.txt"
    if any(t in ts for t in ["sst", "selectivity", "emotional goals"]):
        result["Chapter 5 — Intragenerational Relationships (SST)"] = "chapter5_peers.md.txt"
    if any(t in ts for t in ["gold", "sibling", "loyal", "apathetic", "congenial"]):
        result["Chapter 5 — Sibling & Peer Relationships (Gold's Typology)"] = "chapter5_peers.md.txt"
    if any(t in ts for t in ["ambivalence", "solidarity", "consensual", "affectual",
                              "functional", "intergenerational"]):
        result["Chapter 6 — Intergenerational Relationships (Solidarity & Ambivalence)"] = "chapter6_family.md.txt"
    if any(t in ts for t in ["social identity", "sit", "stereotype"]):
        result["Chapter 3 — Stereotypes & Attitudes (SIT)"] = "chapter3_stereotypes.md.txt"
    return result


# ---------------------------------------------------------------------------
# Sidebar — Reference library (collapsed by default)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("📚 Reference Library")
    st.caption("Source material for each chapter used in this tool.")
    for label, filename in CHAPTER_FILES.items():
        with st.expander(label):
            st.markdown(load_chapter(filename))

# ---------------------------------------------------------------------------
# Session state — restored from URL query params so a page refresh keeps place
# ---------------------------------------------------------------------------
_qp = st.query_params

if "step" not in st.session_state:
    try:
        st.session_state.step = int(_qp.get("step", 0))
    except (ValueError, TypeError):
        st.session_state.step = 0

if "responses" not in st.session_state:
    try:
        st.session_state.responses = json.loads(_qp.get("responses", "{}"))
    except (ValueError, TypeError):
        st.session_state.responses = {}

if "rel_selection" not in st.session_state:
    _rs = _qp.get("rel_selection", "")
    st.session_state.rel_selection = _rs if _rs else None

# Write current state to URL every render so the address bar always reflects it
st.query_params["step"] = str(st.session_state.step)
st.query_params["responses"] = json.dumps(st.session_state.responses)
st.query_params["rel_selection"] = st.session_state.rel_selection or ""

# ---------------------------------------------------------------------------
# Shared: progress bar (hidden on welcome)
# ---------------------------------------------------------------------------
STEP_LABELS = ["Welcome", "Who is this about?", "Five Questions", "Your Results"]
if st.session_state.step > 0:
    st.progress(
        st.session_state.step / 3,
        text=f"Step {st.session_state.step} of 3 — {STEP_LABELS[st.session_state.step]}",
    )
    st.markdown("")

# ---------------------------------------------------------------------------
# ── STEP 0 — Welcome ────────────────────────────────────────────────────────
# ---------------------------------------------------------------------------
if st.session_state.step == 0:

    st.markdown("## 🌉 The Family Bridge")
    st.markdown("##### A Communication Discovery Tool &nbsp;·&nbsp; COMM 4190, University of Idaho")
    st.divider()

    with st.container(border=True):
        st.markdown(
            """
Hi! I'm so glad you're trying this out.

As part of my studies at the University of Idaho for **COMM 4190**, I've been learning
about how the ways we talk to each other change and grow as we get older. Sometimes, even
when we love each other, we can get stuck in *"communication ruts"* without even realizing it.

I built this tool to help our family — and others — see those patterns more clearly.
**This isn't a test, and there are no wrong answers.** It's just a way to understand how
we perceive our relationships, and how we can make our time together even more meaningful.

Think of these five questions as the start of a **'Dear Abby'** conversation. Your answers
will help the app suggest research-backed ways to communicate with more heart and less *"static."*
            """
        )

    st.markdown("")
    if st.button("Let's Begin →", type="primary", use_container_width=True):
        st.session_state.step = 1
        st.rerun()

    st.divider()
    st.caption(
        "Based on Harwood & Kunkel's *Communication and Aging* · "
        "Theories: SST · CPA · CEM · Gold's Typology · Solidarity Model · SIT · Stereotype Threat"
    )

# ---------------------------------------------------------------------------
# ── STEP 1 — Relationship picker ────────────────────────────────────────────
# ---------------------------------------------------------------------------
if st.session_state.step == 1:
    label_to_key = {v: k for k, v in RELATIONSHIP_LABELS.items()}
    sel = st.session_state.rel_selection

    st.markdown("## Who is this conversation about?")
    st.markdown(
        "Choose the person this situation involves. "
        "Your answer determines whether the app applies **intergenerational** "
        "(across age groups) or **intragenerational** (same generation) frameworks."
    )
    st.markdown("")

    col_l, col_r = st.columns(2, gap="large")

    with col_l:
        with st.container(border=True):
            st.markdown("#### 🔵 Same Generation")
            st.caption("Intragenerational — same life stage")
            st.markdown("")
            for label in ["Spouse / Partner", "Sibling", "Peer / Friend"]:
                is_sel = sel == label
                if st.button(
                    ("✓  " if is_sel else "") + label,
                    key=f"rel_{label}",
                    use_container_width=True,
                    type="primary" if is_sel else "secondary",
                ):
                    st.session_state.rel_selection = label
                    st.rerun()

    with col_r:
        with st.container(border=True):
            st.markdown("#### 🟠 Different Generation")
            st.caption("Intergenerational — different life stages")
            st.markdown("")
            for label in ["Adult Child", "Parent", "Grandchild", "Grandparent"]:
                is_sel = sel == label
                if st.button(
                    ("✓  " if is_sel else "") + label,
                    key=f"rel_{label}",
                    use_container_width=True,
                    type="primary" if is_sel else "secondary",
                ):
                    st.session_state.rel_selection = label
                    st.rerun()

    st.markdown("")
    if sel:
        rel_key = label_to_key[sel]
        ctx = RELATIONSHIP_MAP[rel_key]
        badge = "🔵" if ctx == "intragenerational" else "🟠"
        st.info(f"{badge} **{sel}** — *{ctx}* relationship", icon=None)
    else:
        st.info("Select one person above to continue.", icon=None)

    st.markdown("")
    col_back, col_next = st.columns([1, 3])
    with col_back:
        if st.button("← Back", use_container_width=True, key="s1_back"):
            st.session_state.step = 0
            st.session_state.responses = {}
            st.session_state.rel_selection = None
            st.rerun()
    with col_next:
        if st.button(
            "Next →", type="primary", disabled=(not sel),
            use_container_width=True, key="s1_next",
        ):
            st.session_state.responses["relationship_type"] = label_to_key[sel]
            st.session_state.step = 2
            st.rerun()

# ---------------------------------------------------------------------------
# ── STEP 2 — Five questions ──────────────────────────────────────────────────
# ---------------------------------------------------------------------------
elif st.session_state.step == 2:

    rel_key   = st.session_state.responses.get("relationship_type", "")
    rel_label = RELATIONSHIP_LABELS.get(rel_key, rel_key)
    context   = RELATIONSHIP_MAP.get(rel_key, "unknown")
    ctx_label = "Intragenerational" if context == "intragenerational" else "Intergenerational"

    st.markdown(f"## Five Questions")
    st.markdown(
        f"About your relationship with your **{rel_label}** &nbsp;·&nbsp; "
        f"*{ctx_label}* &nbsp;·&nbsp; No wrong answers."
    )
    st.divider()

    answers: dict = {}

    # ── Q1 — SST ──────────────────────────────────────────────────────────
    with st.container(border=True):
        st.markdown(
            "**1 of 5 &nbsp;·&nbsp; What feels most important to you right now?**\n\n"
            "When you think about the future or big life changes, what matters most?"
        )
        st.caption("Socioemotional Selectivity Theory (SST) · Chapter 5")
        q1 = st.radio(
            "q1",
            options=[
                "❤️  Staying close to the people I already love — depth over breadth",
                "🔭  Staying productive, learning, and exploring what comes next",
                "⚖️  A genuine mix of both",
            ],
            index=None,
            label_visibility="collapsed",
        )
    sst_map = {
        "❤️  Staying close to the people I already love — depth over breadth": "emotional",
        "🔭  Staying productive, learning, and exploring what comes next":      "knowledge",
        "⚖️  A genuine mix of both":                                             "mixed",
    }
    answers["sst_priority"] = sst_map.get(q1, "")
    st.markdown("")

    # ── Q2 — Elderspeak / CPA ─────────────────────────────────────────────
    with st.container(border=True):
        st.markdown(
            "**2 of 5 &nbsp;·&nbsp; Do people ever talk down to you?**\n\n"
            "Even well-meaning family — explaining things you already know, speaking "
            "extra slowly, or using a simpler tone than you need?"
        )
        st.caption("Communication Predicament of Aging (CPA) / Elderspeak · Chapter 7")
        q2 = st.select_slider(
            "q2",
            options=["Never", "Occasionally", "Pretty Often", "All the Time"],
            value="Never",
            label_visibility="collapsed",
        )
    freq_map = {
        "Never": "never", "Occasionally": "sometimes",
        "Pretty Often": "often", "All the Time": "always",
    }
    answers["elderspeak_frequency"] = freq_map[q2]
    st.markdown("")

    # ── Q3 — Solidarity ───────────────────────────────────────────────────
    with st.container(border=True):
        st.markdown(
            "**3 of 5 &nbsp;·&nbsp; Are you on the same page about values?**\n\n"
            "Does your family share a common worldview — or does it sometimes feel "
            "like you're speaking different languages?"
        )
        st.caption("Solidarity Model — Consensual Solidarity · Chapter 6")
        q3 = st.select_slider(
            "q3",
            options=[
                "Completely on the same page",
                "Mostly, with a few differences",
                "We often see things differently",
                "We're rarely on the same page",
            ],
            value="Mostly, with a few differences",
            label_visibility="collapsed",
        )
    alignment_map = {
        "Completely on the same page":     "fully_aligned",
        "Mostly, with a few differences":  "mostly_aligned",
        "We often see things differently": "often_different",
        "We're rarely on the same page":   "very_different",
    }
    answers["solidarity_alignment"] = alignment_map[q3]
    st.markdown("")

    # ── Q4 — Conflict Style ───────────────────────────────────────────────
    if context == "intragenerational":
        q4_title = "**4 of 5 &nbsp;·&nbsp; When conflict comes up with a sibling or spouse…**"
        q4_body  = "Is your instinct to fix it right away, or to keep a little distance to keep the peace?"
        q4_chapter = "Gold's Sibling Typology · Chapter 5"
    else:
        q4_title = "**4 of 5 &nbsp;·&nbsp; When tension comes up with this family member…**"
        q4_body  = "Is your instinct to address it immediately, or to step back and give it space?"
        q4_chapter = "Solidarity Model / Ambivalence Model · Chapter 6"

    with st.container(border=True):
        st.markdown(f"{q4_title}\n\n{q4_body}")
        st.caption(q4_chapter)
        q4 = st.radio(
            "q4",
            options=[
                "🔧  Address it right away — I'd rather fix it than leave it hanging",
                "🕊️  Give it space — a little distance helps keep the peace",
                "🤔  It really depends on the situation",
            ],
            index=None,
            label_visibility="collapsed",
        )
    conflict_map = {
        "🔧  Address it right away — I'd rather fix it than leave it hanging": "fix_immediately",
        "🕊️  Give it space — a little distance helps keep the peace":          "keep_distance",
        "🤔  It really depends on the situation":                               "depends_on_situation",
    }
    answers["conflict_style"] = conflict_map.get(q4, "")
    st.markdown("")

    # ── Q5 — Age Identity / SIT ───────────────────────────────────────────
    with st.container(border=True):
        st.markdown(
            "**5 of 5 &nbsp;·&nbsp; How much does your age define who you are?**\n\n"
            "Is being part of your generation a big part of your identity — or just a number?"
        )
        st.caption("Social Identity Theory (SIT) / Stereotype Threat · Chapter 4")
        q5 = st.select_slider(
            "q5",
            options=[
                "A big part of who I am",
                "Moderately important",
                "Not very important",
                "It's just a number",
            ],
            value="Moderately important",
            label_visibility="collapsed",
        )
    identity_map = {
        "A big part of who I am":  "central_to_who_i_am",
        "Moderately important":    "somewhat_important",
        "Not very important":      "barely_relevant",
        "It's just a number":      "just_a_number",
    }
    answers["age_identity"] = identity_map[q5]

    # ── Validation & navigation ───────────────────────────────────────────
    required = ["sst_priority", "elderspeak_frequency", "solidarity_alignment",
                 "conflict_style", "age_identity"]
    all_answered = all(answers.get(k) for k in required)

    st.markdown("")
    if not all_answered:
        missing = sum(1 for k in required if not answers.get(k))
        st.info(
            f"{'Questions 1 and 4 use' if missing == 2 else 'Question 1 or 4 uses'} "
            f"radio buttons — make sure you've selected an option for each of those.",
            icon="💡",
        )

    col_back, col_submit = st.columns([1, 3])
    with col_back:
        if st.button("← Back", use_container_width=True):
            st.session_state.step = 1
            st.session_state.responses = {}
            st.rerun()
    with col_submit:
        if st.button(
            "💌 Get My Dear Abby Response",
            type="primary",
            disabled=not all_answered,
            use_container_width=True,
        ):
            st.session_state.responses.update(answers)
            st.session_state.step = 3
            st.rerun()

# ---------------------------------------------------------------------------
# ── STEP 3 — Results ─────────────────────────────────────────────────────────
# ---------------------------------------------------------------------------
elif st.session_state.step == 3:

    result = get_abby_response(st.session_state.responses)

    st.markdown("## 💌 Your Dear Abby Response")
    ctx = result["relationship_context"]
    ctx_display = "Intragenerational" if ctx == "intragenerational" else "Intergenerational"
    st.markdown(
        f"**{result['relationship_label']}** &nbsp;·&nbsp; *{ctx_display} relationship*"
    )
    st.divider()

    # ── Theory tags ───────────────────────────────────────────────────────
    st.markdown("**Frameworks detected in your responses:**")
    theories = result["detected_theories"]
    cols = st.columns(min(len(theories), 3))
    for i, theory in enumerate(theories):
        with cols[i % len(cols)]:
            st.success(f"📌 {theory}", icon=None)

    st.markdown("")

    # ── Abby letter ───────────────────────────────────────────────────────
    with st.container(border=True):
        st.markdown(result["abby_response"])

    st.divider()

    # ── Chapter references ────────────────────────────────────────────────
    relevant = _relevant_chapters(result["detected_theories"])
    if relevant:
        st.markdown("#### 📖 Dive Deeper — Source Chapters")
        for chap_label, chap_file in relevant.items():
            with st.expander(chap_label):
                st.markdown(load_chapter(chap_file))

    st.markdown("")
    if st.button("🔄 Start Over", type="secondary", use_container_width=True):
        st.session_state.step = 0
        st.session_state.responses = {}
        st.session_state.rel_selection = None
        st.rerun()

