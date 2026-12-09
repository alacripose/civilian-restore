DOC_ALLOWED = frozenset({"structure: decorative-emphasis", "structure: list-of-three"})
WORD_BUDGET = 24


def paragraphs_of(text):
    out, buf = [], []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            if buf:
                out.append(" ".join(buf))
                buf = []
            continue
        buf.append(stripped)
    if buf:
        out.append(" ".join(buf))
    return out


def scanned_of(paragraphs):
    return [p for p in paragraphs
            if not (p.startswith("#") or p.startswith("|") or p.startswith("```"))]


def findings_of(text, checker, document=True):
    findings = []
    paragraphs = paragraphs_of(text)
    for index, para in enumerate(paragraphs, 1):
        if para.startswith("#") or para.startswith("|") or para.startswith("```"):
            continue
        rules = []
        for sentence in checker.sentences_of(para) or [para]:
            words = checker.count_words(sentence)
            if words > WORD_BUDGET:
                rules.append(f"sentence-budget {words}w")
            for rule in checker.prose_rules(sentence, decoration=not document):
                rules.append(rule)
            for rule in checker.bans(sentence):
                rules.append(rule)
        rules = sorted({r for r in rules if r not in DOC_ALLOWED})
        if rules:
            findings.append({"paragraph": index, "rules": rules, "text": para[:180]})
    return findings, paragraphs
