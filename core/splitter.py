import re


def split_docs(docs, chunk_size=800, chunk_overlap=100):
    chunks = []
    for doc in docs:
        text = doc.get("text", "")
        start = 0

        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk = text[start:end].strip()
            if chunk:
                chunks.append({
                    "content": chunk,
                    "source": doc.get("url"),
                })
            if end == len(text):
                break
            start = max(0, end - chunk_overlap)

    return chunks