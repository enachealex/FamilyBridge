"""
abby_engine.py
--------------
Core diagnostic function for the Aging Communication App.

Takes a dict of survey responses (mapped from 5 conversational questions) and
returns a 'Dear Abby' response grounded in the Key Theoretical Frameworks from
Harwood & Kunkel (aging_communication_logic.md).

Five diagnostic dimensions (one per survey question):
  1. sst_priority          → Socioemotional Selectivity Theory (SST)
  2. elderspeak_frequency  → Communication Predicament of Aging (CPA) / CEM
  3. solidarity_alignment  → Solidarity Model / Ambivalence Model
  4. conflict_style        → Gold's Sibling Typology (intragenerational)
                             Solidarity / Ambivalence (intergenerational)
  5. age_identity          → Social Identity Theory (SIT) / Stereotype Threat

Relationship classification:
  Intragenerational  — same generation (spouse, sibling, peer/friend)
  Intergenerational  — different generation (adult child, parent, grandchild, grandparent)
"""

# ---------------------------------------------------------------------------
# Relationship → generation context mapping
# ---------------------------------------------------------------------------

RELATIONSHIP_MAP: dict[str, str] = {
    "spouse":         "intragenerational",
    "sibling":        "intragenerational",
    "peer_friend":    "intragenerational",
    "adult_child":    "intergenerational",
    "parent":         "intergenerational",
    "grandchild":     "intergenerational",
    "grandparent":    "intergenerational",
}

RELATIONSHIP_LABELS: dict[str, str] = {
    "spouse":         "Spouse / Partner",
    "sibling":        "Sibling",
    "peer_friend":    "Peer / Friend",
    "adult_child":    "Adult Child",
    "parent":         "Parent",
    "grandchild":     "Grandchild",
    "grandparent":    "Grandparent",
}

# ---------------------------------------------------------------------------
# Main diagnostic function
# ---------------------------------------------------------------------------

def get_abby_response(responses: dict) -> dict:
    """
    Analyzes survey responses and returns a diagnostic result with a Dear Abby response.

    Parameters
    ----------
    responses : dict
        relationship_type     (str) — One of RELATIONSHIP_MAP keys.
        sst_priority          (str) — "emotional" | "knowledge" | "mixed"
        elderspeak_frequency  (str) — "never" | "sometimes" | "often" | "always"
        solidarity_alignment  (str) — "fully_aligned" | "mostly_aligned"
                                      "often_different" | "very_different"
        conflict_style        (str) — "fix_immediately" | "keep_distance"
                                      "depends_on_situation"
        age_identity          (str) — "central_to_who_i_am" | "somewhat_important"
                                      "barely_relevant" | "just_a_number"

    Returns
    -------
    dict
        relationship_context (str)  — "intragenerational" or "intergenerational"
        relationship_label   (str)  — Human-readable relationship name
        detected_theories    (list) — Theory name strings
        abby_response        (str)  — Markdown Dear Abby letter with bolded key terms
    """
    rel       = responses.get("relationship_type", "")
    context   = RELATIONSHIP_MAP.get(rel, "unknown")
    rel_label = RELATIONSHIP_LABELS.get(rel, rel.replace("_", " ").title())

    detected: list[str] = []
    advice_blocks: list[str] = []

    # -----------------------------------------------------------------------
    # Q1 — SST: "What feels most important to you right now?"
    #      sst_priority: "emotional" | "knowledge" | "mixed"
    # -----------------------------------------------------------------------
    sst = responses.get("sst_priority", "")

    if sst == "emotional":
        detected.append("Socioemotional Selectivity Theory (SST)")
        if context == "intragenerational":
            advice_blocks.append(
                "**On what matters most to you right now:**\n\n"
                "Your instinct to prioritize closeness over expansion is not retreat — "
                "it is one of the most well-documented patterns in aging research. "
                "**Socioemotional Selectivity Theory (SST)** explains that as our perceived "
                "time horizon becomes more finite, we naturally shift away from "
                "**knowledge-seeking goals** (building networks, learning from new people) "
                "and toward **emotional goals** (deepening the connections that already carry "
                "meaning). With a same-generation partner, sibling, or close friend, this "
                "shift often intensifies the existing bond — a tremendous source of strength.\n\n"
                "The practical implication: be intentional about *naming* this to the people "
                "around you. A simple 'I value this relationship more than ever' prevents "
                "others from misreading your selectivity as pulling away."
            )
        else:
            advice_blocks.append(
                "**On what matters most to you right now:**\n\n"
                "**Socioemotional Selectivity Theory (SST)** tells us that prioritizing "
                "**emotional goals** over **knowledge-seeking goals** is a healthy and "
                "natural shift across the lifespan — not a sign of withdrawal. However, in "
                "**intergenerational** relationships this shift can create a subtle mismatch: "
                "a younger family member may still be in a knowledge-seeking phase "
                "(networking, expanding, achieving), while you are focused on deepening and "
                "slowing down. Neither is wrong — they are simply at different points on the "
                "SST spectrum.\n\n"
                "Opening a direct conversation about *what this relationship means to each of "
                "you right now* can bridge that gap far more effectively than either side "
                "guessing at the other's motivations."
            )

    elif sst == "knowledge":
        detected.append("Socioemotional Selectivity Theory (SST) — Knowledge Phase")
        advice_blocks.append(
            "**On what matters most to you right now:**\n\n"
            "You are currently leading with **knowledge-seeking goals** — staying "
            "productive, learning, and exploring what comes next. "
            "**Socioemotional Selectivity Theory (SST)** observes that this orientation "
            "tends to be more active earlier in life, but research shows it can remain "
            "strong as long as people feel they have meaningful time and possibility ahead "
            "of them. That is genuinely healthy.\n\n"
            "The one thing to watch: if those around you have already shifted toward "
            "**emotional goals**, they may interpret a knowledge focus as busyness or "
            "emotional unavailability. Being explicit — 'I want to stay connected *and* "
            "stay engaged with the world' — keeps both values visible to the people "
            "who matter most."
        )

    else:  # mixed
        detected.append("Socioemotional Selectivity Theory (SST) — Balanced")
        advice_blocks.append(
            "**On what matters most to you right now:**\n\n"
            "You are holding **emotional goals** and **knowledge-seeking goals** "
            "simultaneously — a balance **Socioemotional Selectivity Theory (SST)** "
            "describes as characteristic of people who feel both the weight of finite time "
            "*and* the pull of continued possibility. This is a position of real relational "
            "flexibility. The invitation: be curious about where the other person in this "
            "relationship sits on that same spectrum. Their dominant goal may differ from "
            "yours, and naming that difference openly can prevent a lot of unspoken friction."
        )

    # -----------------------------------------------------------------------
    # Q2 — Elderspeak / CPA: "Do people talk down to you?"
    #      elderspeak_frequency: "never" | "sometimes" | "often" | "always"
    # -----------------------------------------------------------------------
    elderspeak = responses.get("elderspeak_frequency", "")

    if elderspeak in ("often", "always"):
        detected.append("Communication Predicament of Aging (CPA) / Elderspeak")
        advice_blocks.append(
            "**On feeling talked down to:**\n\n"
            "What you are experiencing has a name: the "
            "**Communication Predicament of Aging (CPA)**. This is a self-reinforcing cycle "
            "where physical or social markers of age trigger well-meaning but patronizing "
            "adjustments in how others speak — slower pace, simpler vocabulary, louder "
            "volume, higher pitch. Researchers call this pattern **elderspeak**, and studies "
            "consistently show it is experienced as a signal of incompetence. Over time, "
            "this erodes **self-esteem** and can suppress the very cognitive and social "
            "engagement it claims to support.\n\n"
            "The antidote is the **Communication Enhancement Model (CEM)** — a virtuous "
            "cycle that begins with **Person-Centered Communication**: the speaker attends "
            "to *your* individual needs rather than assumptions about your age group. You "
            "can actively start that shift by naming the pattern calmly and directly: "
            "'I follow you fine at a normal pace' is not a complaint — it is the kind of "
            "honest feedback that steers relationships out of the CPA cycle and toward "
            "genuine communication that respects your **autonomy**."
        )

    elif elderspeak == "sometimes":
        detected.append("Communication Enhancement Model (CEM) — Early Awareness")
        advice_blocks.append(
            "**On feeling occasionally talked down to:**\n\n"
            "The fact that this happens *sometimes* is worth paying attention to — not with "
            "alarm, but with curiosity. The **Communication Predicament of Aging (CPA)** "
            "often starts subtly: a slightly slower explanation here, an unnecessary "
            "clarification there. Left unaddressed, these micro-moments accumulate into a "
            "pattern of **over-accommodation** that both parties stop noticing.\n\n"
            "The **Communication Enhancement Model (CEM)** prescribes a proactive response: "
            "when you catch it happening, gently name it in the moment. This keeps the "
            "interaction on the path of **Person-Centered Communication** — responsive to "
            "*you* as an individual, not to a stereotype of your age group."
        )

    else:  # never
        detected.append("Communication Enhancement Model (CEM) — Active")
        advice_blocks.append(
            "**On how people speak with you:**\n\n"
            "Rarely or never feeling talked down to is a genuinely positive signal. It "
            "suggests the relationships around you are already operating close to the "
            "**Communication Enhancement Model (CEM)** — a 'virtuous cycle' where "
            "**Person-Centered Communication** is the default, your **autonomy** is "
            "respected, and interactions reinforce rather than erode your sense of "
            "competence and worth. Name it and protect it. When the pattern does slip "
            "occasionally — and it will — your track record of direct, confident "
            "communication will make correction easier and less charged."
        )

    # -----------------------------------------------------------------------
    # Q3 — Solidarity: "Are we on the same page about our values?"
    #      solidarity_alignment: "fully_aligned" | "mostly_aligned"
    #                             "often_different" | "very_different"
    # -----------------------------------------------------------------------
    solidarity = responses.get("solidarity_alignment", "")

    if solidarity == "very_different":
        if context == "intergenerational":
            detected.append("Solidarity Model — Consensual Gap / Ambivalence Model")
            advice_blocks.append(
                "**On shared values across generations:**\n\n"
                "Feeling like you and your family are 'speaking different languages' is one "
                "of the clearest signs of a **consensual solidarity** gap. The "
                "**Solidarity Model** measures family bonds along three dimensions: "
                "*affectual solidarity* (emotional closeness), *functional solidarity* "
                "(practical help and care), and *consensual solidarity* (shared values and "
                "worldview). When the consensual dimension strains, it puts pressure on the "
                "others: you may be doing a lot *for* each other while feeling fundamentally "
                "misunderstood.\n\n"
                "The **Ambivalence Model** validates the feeling this creates: a simultaneous "
                "experience of deep love and genuine frustration. Both feelings are real, and "
                "neither cancels the other out. The most productive move is to name one "
                "*specific* difference to address — not a blanket 'we see the world "
                "differently' — which gives the conversation a foothold for "
                "**Collaborative** problem-solving rather than an unwinnable debate."
            )
        else:
            detected.append("Solidarity Model — Values Divergence / U-Shaped Curve")
            advice_blocks.append(
                "**On shared values with a same-generation partner or sibling:**\n\n"
                "Feeling out of sync on values with a long-term partner or sibling is "
                "disorienting precisely *because* the shared history is supposed to create "
                "alignment. The **Solidarity Model**'s *consensual solidarity* dimension "
                "captures this: over time, individual life experiences can pull two people's "
                "worldviews apart even when the emotional bond stays strong.\n\n"
                "For long-term marriages, this may connect to what researchers call the "
                "**U-shaped curve of marital satisfaction** — where middle-life brings the "
                "most friction, and later life offers renewed closeness once career and "
                "child-rearing pressures ease. The key question to ask together: is this "
                "values gap *new*, or has it always existed but is only now more visible? "
                "That distinction determines whether this calls for **Relational Maintenance** "
                "or a deeper, more honest conversation."
            )

    elif solidarity == "often_different":
        if context == "intergenerational":
            detected.append("Solidarity Model — Consensual Strain / Ambivalence")
            advice_blocks.append(
                "**On navigating value differences across generations:**\n\n"
                "A recurring sense that your family is on different pages points to strain "
                "in the **consensual solidarity** dimension of the **Solidarity Model**. "
                "This does not mean the relationship is failing — it means the "
                "*shared-values* dimension needs intentional attention alongside the "
                "emotional and functional ones.\n\n"
                "The **Ambivalence Model** is especially useful here: it reminds us that "
                "contradictions — 'I love this person *and* we see the world so differently' "
                "— are structurally built into intergenerational family relationships. "
                "Acknowledging that contradiction openly, rather than requiring one side to "
                "concede, is often the most stabilizing move a family can make."
            )
        else:
            detected.append("Solidarity Model — Growing Divergence")
            advice_blocks.append(
                "**On value alignment with a same-generation partner or sibling:**\n\n"
                "Some divergence in values within long-term same-generation relationships is "
                "normal — and the **Solidarity Model** would note that as long as "
                "*affectual* and *functional* solidarity remain strong, a relationship can "
                "tolerate significant **consensual solidarity** differences. The risk comes "
                "when those differences start to *feel personal* rather than incidental. "
                "**Relational Maintenance** — regular, non-conflict conversations that "
                "affirm the bond's importance — creates the buffer that keeps value "
                "differences from becoming destabilizing."
            )

    elif solidarity == "mostly_aligned":
        detected.append("Solidarity Model — Mostly Aligned")
        advice_blocks.append(
            "**On shared values and family alignment:**\n\n"
            "Mostly shared values are a genuine relational asset. In the language of the "
            "**Solidarity Model**, strong **consensual solidarity** — the sense of 'we see "
            "the world the same way' — acts as a buffer when *affectual* or *functional* "
            "solidarity comes under pressure. The occasional 'different language' moment is "
            "healthy: it signals that both people are still growing. The priority is ensuring "
            "those moments don't quietly accumulate into perceived distance. Name the "
            "alignment when you feel it, not only the friction."
        )

    # fully_aligned: a positive signal — no additional block needed

    # -----------------------------------------------------------------------
    # Q4 — Conflict Style: "Fix it or keep distance?"
    #      conflict_style: "fix_immediately" | "keep_distance" | "depends_on_situation"
    #      → Gold's Sibling Typology (intragenerational)
    #      → Solidarity / Ambivalence (intergenerational)
    # -----------------------------------------------------------------------
    conflict = responses.get("conflict_style", "")

    if context == "intragenerational":
        if conflict == "fix_immediately":
            detected.append("Gold's Sibling Typology — Loyal / Intimate")
            advice_blocks.append(
                "**On your instinct when conflict arises:**\n\n"
                "A drive to resolve conflict immediately signals what "
                "**Gold's Sibling Typology** would classify as a **Loyal** or **Intimate** "
                "bond style — the highest-functioning categories in Gold's framework. They "
                "reflect a relationship where the underlying care is strong enough that "
                "ruptures feel genuinely intolerable.\n\n"
                "One caution: 'fix it immediately' can sometimes mean *one* person does all "
                "the emotional labor of repairing while the other simply receives the repair. "
                "If that asymmetry persists, even a Loyal bond can develop quiet resentment. "
                "**Relational Maintenance** works best when both parties are actively "
                "investing — not just one person persistently bridging the gap."
            )

        elif conflict == "keep_distance":
            detected.append("Gold's Sibling Typology — Apathetic / Congenial")
            advice_blocks.append(
                "**On your instinct when conflict arises:**\n\n"
                "A preference for distance over direct resolution maps to what "
                "**Gold's Sibling Typology** calls an **Apathetic** or **Congenial** "
                "relationship style. Congenial bonds are pleasant but emotionally shallow; "
                "Apathetic bonds are characterized by low investment from both sides. "
                "Neither necessarily *harms* the relationship on the surface — but both "
                "allow unresolved tension to quietly accumulate beneath it.\n\n"
                "Worth asking yourself: is the preference for distance a communication "
                "style you genuinely find comfortable, or is it a learned strategy to avoid "
                "the discomfort of past conflicts? If it's the latter, the **Hostile** end "
                "of Gold's spectrum may be closer than it appears. Small, low-stakes bids "
                "for reconnection — not grand reconciliations — are the most sustainable "
                "path for shifting an Apathetic bond toward **Congenial** or eventually "
                "**Loyal**."
            )

        else:  # depends_on_situation
            detected.append("Gold's Sibling Typology — Congenial / Flexible")
            advice_blocks.append(
                "**On your instinct when conflict arises:**\n\n"
                "A context-dependent conflict style is consistent with what "
                "**Gold's Sibling Typology** calls a **Congenial** bond — warm, pragmatic, "
                "and responsive to the situation at hand. This flexibility is actually a "
                "healthy trait: it means you are reading the relationship rather than "
                "applying a rigid script to every disagreement.\n\n"
                "The developmental question for Congenial bonds in later life is whether "
                "the connection deepens toward **Loyal** or drifts toward **Apathetic** "
                "over time. That trajectory is not automatic — it results from intentional "
                "**Relational Maintenance**: consistent, small bids for closeness and "
                "noticing when the other person makes them too."
            )

    else:  # intergenerational
        if conflict == "fix_immediately":
            detected.append("Solidarity Model — High Affectual Solidarity")
            advice_blocks.append(
                "**On your instinct when conflict arises:**\n\n"
                "A strong drive to repair conflict quickly in an intergenerational "
                "relationship reflects high **affectual solidarity** — the emotional "
                "closeness dimension of the **Solidarity Model**. The bond matters enough "
                "that ruptures feel urgent. That is a real strength.\n\n"
                "One nuance: in **intergenerational** dynamics, urgency to fix things can "
                "tip from genuine care into a **Directive** support style — where one "
                "person steers the repair in a way that feels controlling to the other. "
                "A **Collaborative** approach asks both parties what *they* need from the "
                "resolution, rather than one person proposing a fix and the other "
                "accepting it."
            )

        elif conflict == "keep_distance":
            detected.append("Ambivalence Model — Protective Distancing")
            advice_blocks.append(
                "**On your instinct when conflict arises:**\n\n"
                "Preferring distance over direct resolution in an intergenerational "
                "relationship often reflects the **Ambivalence Model** in action: when "
                "love and frustration coexist, direct conflict feels too risky, and "
                "distance becomes a protective strategy. This is understandable — and it "
                "deserves to be named rather than silently enacted.\n\n"
                "The **Solidarity Model** flags a risk: sustained distance erodes "
                "*affectual solidarity* (emotional closeness) over time, even when "
                "*functional solidarity* (practical help) keeps running. Consider whether "
                "there is a smaller, safer version of the difficult conversation available "
                "— a 'fifteen-minute version' of what feels like a two-hour argument — "
                "that could clear the air without requiring a full confrontation."
            )

        else:  # depends_on_situation
            detected.append("Solidarity Model — Contextual Engagement")
            advice_blocks.append(
                "**On your instinct when conflict arises:**\n\n"
                "Reading the situation before deciding how to engage is a mature "
                "intergenerational communication strategy. Across generations, what counts "
                "as appropriate conflict engagement can differ significantly — one "
                "generation may prize directness while another values harmony and "
                "face-saving. The **Solidarity Model** affirms that as long as *affectual "
                "solidarity* (emotional closeness) remains active, the relationship can "
                "accommodate considerable variation in conflict style.\n\n"
                "One thing to watch: that 'it depends' doesn't become a habit of "
                "indefinite deferral where difficult conversations never quite happen."
            )

    # -----------------------------------------------------------------------
    # Q5 — Age Identity: "How much does your age define you?"
    #      age_identity: "central_to_who_i_am" | "somewhat_important"
    #                     "barely_relevant" | "just_a_number"
    # -----------------------------------------------------------------------
    age_id = responses.get("age_identity", "")

    if age_id == "central_to_who_i_am":
        detected.append("Social Identity Theory (SIT) — Strong Age Identity")
        advice_blocks.append(
            "**On how much your age defines you:**\n\n"
            "A strong sense of age as a core part of your identity is exactly what "
            "**Social Identity Theory (SIT)** predicts: when we invest in a social "
            "category — in this case an age cohort and its culture, values, and shared "
            "experiences — that **in-group** membership becomes a source of genuine pride, "
            "meaning, and community. This is a strength.\n\n"
            "The complexity is that a strong age identity can also increase vulnerability "
            "to **Stereotype Threat** — the subtle cognitive burden that arises when you "
            "are aware that negative stereotypes about your age group exist. Research shows "
            "that when members of a group are reminded of a stereotype (e.g., 'older adults "
            "are slow to adapt'), even implicitly, the cognitive effort of managing that "
            "awareness can affect performance. The protective factor is a *multifaceted* "
            "identity — so that when age-based assumptions appear, they do not destabilize "
            "your entire sense of who you are."
        )

    elif age_id == "somewhat_important":
        detected.append("Social Identity Theory (SIT) — Balanced Identity")
        advice_blocks.append(
            "**On how much your age defines you:**\n\n"
            "Holding age as 'somewhat important' — real but not overriding — reflects a "
            "healthy middle ground within **Social Identity Theory (SIT)**. Your "
            "**in-group** membership in an age cohort contributes to your identity without "
            "dominating it, which makes you less susceptible to acute **Stereotype Threat** "
            "and more likely to communicate across generational lines with genuine "
            "flexibility. That's a real communication asset — one worth being intentional "
            "about cultivating."
        )

    elif age_id in ("barely_relevant", "just_a_number"):
        detected.append("Social Identity Theory (SIT) — Identity Distancing")
        advice_blocks.append(
            "**On how much your age defines you:**\n\n"
            "Treating age as barely relevant or 'just a number' is often a healthy act of "
            "resistance against reductive labeling — and **Social Identity Theory (SIT)** "
            "acknowledges that **out-group** pressure to accept a limiting identity can be "
            "real and harmful.\n\n"
            "However, SIT also notes that complete distancing from an **in-group** can "
            "leave a person relationally isolated from peers who *do* find shared meaning "
            "in that identity. There is also a practical risk: others may still be "
            "categorizing you by age in their communication choices even if you are not "
            "categorizing yourself that way. Understanding **Intergroup Communication** "
            "dynamics — even if you don't personally endorse them — helps you navigate "
            "age-based assumptions more skillfully when they arise."
        )

    # -----------------------------------------------------------------------
    # Build the complete Dear Abby letter
    # -----------------------------------------------------------------------
    context_label = (
        "Intragenerational" if context == "intragenerational" else "Intergenerational"
    )

    salutation = (
        f"**Dear Reader,**\n\n"
        f"*You are navigating an **{context_label}** relationship with your "
        f"**{rel_label}**. Here is what decades of communication research say — "
        f"and what it suggests you try.*\n\n"
        "---\n\n"
    )

    closing = (
        "\n\n---\n\n"
        "*A final reflection: every pattern identified above points toward the same "
        "antidote — the **Communication Enhancement Model (CEM)**. Replace assumptions "
        "with curiosity. Replace **over-accommodation** and **elderspeak** with "
        "**Person-Centered Communication**. Protect **autonomy** — yours and theirs. "
        "The goal is not a perfect relationship, but an honest one: built one real "
        "conversation at a time.*\n\n"
        "*— With care, Abby*"
    )

    abby_letter = salutation + "\n\n".join(advice_blocks) + closing

    return {
        "relationship_context": context,
        "relationship_label":   rel_label,
        "detected_theories":    detected,
        "abby_response":        abby_letter,
    }

