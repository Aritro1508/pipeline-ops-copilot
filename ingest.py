import pathlib, re
from rag import col, embed_docs

def chunks(path):
    text = path.read_text()
    title = text.splitlines()[0].lstrip("# ").strip()
    for i, sec in enumerate(re.split(r"\n(?=## )", text)):
        sec = sec.strip()
        if len(sec) > 80:
            heading = sec.splitlines()[0].lstrip("# ").strip()
            yield {"id": f"{path.stem}-{i}", "text": f"{title} > {heading}\n{sec}",
                   "source": path.name, "section": heading}

if __name__ == "__main__":
    items = [c for p in sorted(pathlib.Path("data").glob("*.md")) for c in chunks(p)]
    col.upsert(
        ids=[c["id"] for c in items],
        documents=[c["text"] for c in items],
        embeddings=embed_docs([c["text"] for c in items]),
        metadatas=[{"source": c["source"], "section": c["section"]} for c in items],
    )
    print(f"Indexed {len(items)} chunks")