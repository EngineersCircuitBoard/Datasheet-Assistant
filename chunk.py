import pymupdf

def split_text(text, size=200, overlap=40):
    words = text.split()
    pieces = []
    step = size - overlap
    for start in range(0, len(words), step):
        piece = words[start:start + size]
        pieces.append(" ".join(piece))
        if start + size >= len(words):
            break
    return pieces

def make_chunks(pdf_path, source_name):
    doc = pymupdf.open(pdf_path)
    chunks = []
    for page_num, page in enumerate(doc, start=1):
        text = page.get_text()
        if not text.strip():
            continue
        for piece in split_text(text):
            words = piece.split()
            numeric = sum(1 for w in words if any(ch.isdigit() for ch in w))
            if numeric / len(words) > 0.5:
                continue
            chunks.append({
                "source": source_name,
                "page": page_num,
                "text": piece,
            })
    return chunks
