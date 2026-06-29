import json

def load_doc(path="data/json/acres.json"):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def clean_url(url: str) -> str:
    return url.replace("[", "").replace("]", "").strip()


def is_bad_line(line: str) -> bool:
    bad_patterns = [
        "Full list of actions",
        "Table",
        "Part of",
        "Published on",
        "Last updated",
        "View document",
        "Download",
        "cookie",
        "privacy",
    ]

    line_lower = line.lower()
    return any(p.lower() in line_lower for p in bad_patterns)


def is_incomplete_sentence(text: str) -> bool:
    """
    Detect truncated / broken lines like:
    'The lev', 'ACRES Gen', etc.
    """

    words = text.split()

    if len(words) <= 4:
        return True

    if text.endswith("..."):
        return True

    # very common gov.ie truncation artifact
    if len(text) < 25 and not text.endswith("."):
        return True

    return False

import re
def fix_broken_sentences(text_list):
    merged = []
    buffer = ""

    for line in text_list:
        line = line.strip()
        if not line:
            continue

        if buffer:
            buffer += " " + line
        else:
            buffer = line

        if re.search(r"[.!?]$", buffer):
            merged.append(buffer.strip())
            buffer = ""

    if buffer and len(buffer.split()) > 5:
        merged.append(buffer.strip())

    return merged

def build_chunks(doc):
    chunks = []

    for idx, section in enumerate(doc["sections"]):
        heading = section["heading"]
        content = section["content"]

        if not content:
            continue

        cleaned = []

        for c in content:
            c = c.strip()

            if not c:
                continue

            if is_bad_line(c):
                continue

            

            cleaned.append(c)
        cleaned = fix_broken_sentences(cleaned)
        text = "\n".join(cleaned).strip()

        if len(text) < 60:
            continue

        chunk = {
            "id": f"{doc['title'][:10]}_{idx}",
            "text": f"{heading}\n\n{text}",
            "metadata": {
                "title": doc["title"],
                "url": doc["url"].replace("[", "").replace("]", ""),
                "section": heading
            }
        }

        chunks.append(chunk)

    return chunks

def main():
    doc = load_doc()
    chunks = build_chunks(doc)

    print(f"Total chunks: {len(chunks)}")

    # 🔥 ADD THIS
    with open("data/json/acres_chunks.json", "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2)

    print("Saved → data/json/acres_chunks.json")


if __name__ == "__main__":
    main()