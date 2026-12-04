import re
from datetime import datetime

# Conservative text-pattern indicators. These are not legal interpretations.
PATTERNS = {
    "data localization / transfer": {
        "local": [r"\bmust be stored in\b", r"\bshall be stored in\b", r"\bmust remain within\b", r"\bshall remain within\b", r"\bmust not be transferred\b", r"\bshall not be transferred\b"],
        "cross_border": [r"\bmay be transferred\b", r"\bcan be transferred\b", r"\bmay be accessed from\b", r"\bcan be accessed from\b", r"\btransfer.*outside\b"],
    },
    "retention / deletion": {
        "retain": [r"\bmust retain\b", r"\bshall retain\b", r"\bmust keep\b", r"\bshall keep\b"],
        "delete": [r"\bmust delete\b", r"\bshall delete\b", r"\bmust erase\b", r"\bshall erase\b"],
    },
    "disclosure / confidentiality": {
        "disclose": [r"\bmust disclose\b", r"\bshall disclose\b", r"\bmust provide\b", r"\bshall provide\b"],
        "restrict": [r"\bmust not disclose\b", r"\bshall not disclose\b", r"\bmust keep confidential\b", r"\bshall keep confidential\b"],
    },
}

def split_sentences(text):
    # Preserve original sentence strings for verbatim evidence.
    parts = re.split(r'(?<=[.!?])\s+|\n+', text.strip())
    return [p.strip() for p in parts if p.strip()]

def match_any(sentence, patterns):
    return any(re.search(p, sentence, flags=re.I) for p in patterns)

def classify(sentence, topic):
    groups = PATTERNS[topic]
    return [name for name, pats in groups.items() if match_any(sentence, pats)]

def analyze_documents(docs, feature="", amendment=""):
    sources = []
    for d in docs:
        sentences = split_sentences(d["text"])
        sources.append({
            "jurisdiction": d.get("jurisdiction", "Unspecified"),
            "title": d.get("title", ""),
            "url": d.get("url", ""),
            "sentences": sentences,
            "segment_count": len(sentences),
        })

    conflicts = []
    for i in range(len(sources)):
        for j in range(i + 1, len(sources)):
            a, b = sources[i], sources[j]
            for topic, groups in PATTERNS.items():
                a_hits = [(s, classify(s, topic)) for s in a["sentences"]]
                b_hits = [(s, classify(s, topic)) for s in b["sentences"]]
                for sa, ca in a_hits:
                    for sb, cb in b_hits:
                        opposite = any(
                            (x == "local" and y == "cross_border") or (x == "cross_border" and y == "local") or
                            (x == "retain" and y == "delete") or (x == "delete" and y == "retain") or
                            (x == "disclose" and y == "restrict") or (x == "restrict" and y == "disclose")
                            for x in ca for y in cb
                        )
                        if opposite:
                            conflicts.append({
                                "topic": topic,
                                "source_a": f"{a['jurisdiction']} — {a['title'] or 'Untitled'}",
                                "quote_a": sa,
                                "source_b": f"{b['jurisdiction']} — {b['title'] or 'Untitled'}",
                                "quote_b": sb,
                                "status": "Potential tension — legal review required",
                                "reason": reason_for(topic),
                            })

    architecture = [
        "Maintain separate regional data stores where the verified legal analysis requires localization.",
        "Use a documented, permission-controlled transfer gateway; block transfers until an approved legal basis and safeguards are recorded.",
        "Keep immutable audit records of access, transfer approvals, deletion requests and policy changes, subject to applicable retention rules.",
        "Implement deletion workflows that propagate to relevant replicas and processors, while recording any legally verified exceptions.",
        "Use jurisdiction-aware policy configuration with effective dates, version history and human approval before deployment.",
        "Do not weaken mandatory individual rights or statutory notification deadlines to satisfy a business preference.",
    ]
    amendment_note = (
        "No amendment was supplied. No amendment impact assessment was performed."
        if not amendment.strip()
        else "A simulated amendment was supplied. This prototype can surface matching text patterns, but does not establish whether the amendment is enacted, valid, applicable or legally conflicting. Compare its exact wording, effective date, scope and exceptions with the source corpus and obtain legal review."
    )
    return {
        "sources": sources,
        "conflicts": conflicts,
        "architecture": architecture,
        "amendment_note": amendment_note,
        "feature": feature,
        "generated_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
    }

def reason_for(topic):
    return {
        "data localization / transfer": "One excerpt appears to restrict or localize data while the other appears to permit cross-border transfer or access. Scope and exceptions may make the rules compatible; verify before concluding a conflict.",
        "retention / deletion": "One excerpt appears to require retention while the other appears to require deletion. Check whether they apply to the same data, purpose, period and legal basis.",
        "disclosure / confidentiality": "One excerpt appears to require disclosure while the other appears to restrict disclosure. Check whether a statutory exception, regulator request or notice procedure reconciles them.",
    }.get(topic, "Opposing text patterns were detected; legal review is required.")

def build_report(result, feature="", amendment=""):
    lines = [
        "# LexForge — Compliance Engineering Draft",
        "",
        f"Generated: {result['generated_at']}",
        "",
        "> DISCLAIMER: This is an automated compliance-engineering draft, not formal legal advice. It does not determine applicability, validity, enforceability or the final interpretation of any law. Qualified legal counsel must review all findings.",
        "",
        "## Proposed product feature",
        feature or "Not supplied.",
        "",
        "## Sources analyzed",
    ]
    for s in result["sources"]:
        lines += [
            f"- Jurisdiction: {s['jurisdiction']}",
            f"  - Title: {s['title'] or 'Not supplied'}",
            f"  - Official URL: {s['url'] or 'Not supplied'}",
            f"  - Text segments: {s['segment_count']}",
        ]
    lines += ["", "## Potential conflict matrix"]
    if not result["conflicts"]:
        lines.append("No potential conflict pattern detected. This does not prove compatibility.")
    for idx, c in enumerate(result["conflicts"], 1):
        lines += [
            f"### {idx}. {c['topic']} — {c['status']}",
            f"- Source A: {c['source_a']}",
            f"- Verbatim excerpt A: > {c['quote_a']}",
            f"- Source B: {c['source_b']}",
            f"- Verbatim excerpt B: > {c['quote_b']}",
            f"- Reason flagged: {c['reason']}",
            "- Review: verify scope, definitions, exceptions, effective dates, hierarchy and authoritative source wording.",
            "",
        ]
    lines += ["## Technical architecture draft"]
    lines += [f"- {x}" for x in result["architecture"]]
    lines += ["", "## Simulated amendment", amendment or "Not supplied.", "", result["amendment_note"]]
    lines += [
        "",
        "## Traceability and limitations",
        "- Excerpts shown above are copied from the text supplied by the user.",
        "- The prototype does not fetch or verify official legal sources or URLs.",
        "- No legal citation is invented; a source title or URL is metadata supplied by the user, not independently authenticated.",
        "- Pattern matching can miss conflicts and can flag text that is reconciled by definitions, exceptions or context.",
        "- Do not deploy a product or make a legal decision based solely on this report.",
    ]
    return "\n".join(lines)
