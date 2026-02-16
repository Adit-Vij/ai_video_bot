"""Script sectioning and keyword extraction."""


def generate_sections(topic, script):
    """Break script into sections and extract keywords."""
    print("[+] Local sectioning")

    sentences = script.replace("\n", " ").split(".")

    chunks = [
        sentences[:3],
        sentences[3:6],
        sentences[6:9],
        sentences[9:12],
        sentences[12:]
    ]

    sections = []

    base = topic.lower()

    for i, chunk in enumerate(chunks):

        text = " ".join(chunk).strip()

        if not text:
            continue

        keywords = extract_keywords(text, base)

        sections.append({
            "name": f"part{i+1}",
            "queries": keywords[:2]
        })

    return sections


def extract_keywords(text, base):
    """Extract relevant keywords from text."""
    words = [
        w.lower()
        for w in text.split()
        if len(w) > 4 and w.isalpha()
    ]

    freq = {}

    for w in words:
        freq[w] = freq.get(w, 0) + 1

    sorted_words = sorted(freq, key=freq.get, reverse=True)

    queries = []

    for w in sorted_words[:4]:
        queries.append(f"{base} {w}")

    if not queries:
        queries = [base, f"{base} concept"]

    return queries
