import re
from rank_bm25 import BM25Okapi
import json
import math
import os

import ollama

FILLER = {"what", "is", "the", "of", "a", "an", "and", "are", "which",
          "it", "does", "how", "do", "in", "to"}

INDEX_FILE = "index.json"
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "llama3.1"
VECTOR_KEY = "embedding"
TOP_K = 8

SYSTEM_PROMPT = """You are an electronics datasheet assistant.
Answer ONLY from the datasheet excerpts you are given.
When asked about a value, list all related values you can find
(min, typical, max, units and test conditions).
After each fact, cite where it came from, like [max30102.pdf p.29].
If the excerpts do not contain the answer, say you could not find it
in the datasheets. Never guess."""


def load_index():
    if os.path.exists(INDEX_FILE):
        with open(INDEX_FILE, encoding="utf-8") as f:
            return json.load(f)
    return []


INDEX = load_index()


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    size_a = math.sqrt(sum(x * x for x in a))
    size_b = math.sqrt(sum(y * y for y in b))
    if size_a == 0 or size_b == 0:
        return 0.0
    return dot / (size_a * size_b)


def retrieve(question):
    # search by meaning
    result = ollama.embed(model=EMBED_MODEL, input="search_query: " + question)
    q_vector = result["embeddings"][0]
    scored = [(cosine(q_vector, item[VECTOR_KEY]), item) for item in INDEX]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    by_meaning = [item for score, item in scored[:4]]

    # search by keyword
    bm25 = BM25Okapi([get_words(item["text"]) for item in INDEX])
    scores = bm25.get_scores(get_words(question))
    ranked = list(zip(scores, INDEX))
    ranked.sort(key=lambda pair: pair[0], reverse=True)
    by_keyword = [item for score, item in ranked[:6]]

    return by_keyword + by_meaning

def get_words(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if w not in FILLER]


def ask(question):
    if not INDEX:
        return "The library is empty. Add a datasheet PDF first."

    chunks = retrieve(question)
    context = "\n\n".join(
        f"[{c['source']} p.{c['page']}]\n{c['text']}" for c in chunks
    )

    response = ollama.chat(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",
             "content": f"Datasheet excerpts:\n\n{context}\n\nQuestion: {question}"},
        ],
        options={"temperature": 0, "num_ctx": 8192},
    )
    return response["message"]["content"]


if __name__ == "__main__":
    print(f"Loaded {len(INDEX)} chunks.")
    while True:
        question = input("\nQuestion (press Enter on an empty line to quit): ").strip()
        if not question:
            break
        print(ask(question))
