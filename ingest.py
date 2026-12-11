import glob
import json
import os
import shutil

import ollama
from chunk import make_chunks

INDEX_FILE = "index.json"
DATASHEET_DIR = "datasheets"
EMBED_MODEL = "nomic-embed-text"
VECTOR_KEY = "embedding"


def load_index():
    if os.path.exists(INDEX_FILE):
        with open(INDEX_FILE, encoding="utf-8") as f:
            return json.load(f)
    return []


def save_index(index):
    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump(index, f)


def add_pdf(pdf_path):
    name = os.path.basename(pdf_path)
    index = load_index()

    if any(item["source"] == name for item in index):
        return f"{name}: already in the library, skipped."

    os.makedirs(DATASHEET_DIR, exist_ok=True)
    saved_path = os.path.join(DATASHEET_DIR, name)
    if os.path.abspath(pdf_path) != os.path.abspath(saved_path):
        shutil.copy(pdf_path, saved_path)

    chunks = make_chunks(saved_path, name)
    if not chunks:
        return f"{name}: no text found (it may be a scanned PDF)."

    texts = ["search_document: " + c["text"] for c in chunks]
    result = ollama.embed(model=EMBED_MODEL, input=texts)

    for chunk, vector in zip(chunks, result["embeddings"]):
        chunk[VECTOR_KEY] = vector

    index.extend(chunks)
    save_index(index)
    return f"{name}: added {len(chunks)} chunks."


def sync_folder():
    os.makedirs(DATASHEET_DIR, exist_ok=True)
    pdfs = sorted(glob.glob(os.path.join(DATASHEET_DIR, "*.pdf")))
    if not pdfs:
        return "No PDFs in the datasheets folder yet."
    messages = []
    for path in pdfs:
        try:
            messages.append(add_pdf(path))
        except Exception as e:
            messages.append(f"{os.path.basename(path)}: failed ({e})")
    return "\n".join(messages)


if __name__ == "__main__":
    print(sync_folder())
