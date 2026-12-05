import os, chromadb
from fastembed import TextEmbedding
from google import genai

GEN_MODEL = os.getenv("GEN_MODEL", "gemini-3.5-flash-lite")  # check AI Studio for a current free-tier model
_emb = TextEmbedding("BAAI/bge-small-en-v1.5")
col = chromadb.PersistentClient(path="chroma_db").get_or_create_collection(
    "runbooks", metadata={"hnsw:space": "cosine"})

def embed_docs(texts): return [v.tolist() for v in _emb.embed(texts)]
def embed_query(q): return next(iter(_emb.query_embed(q))).tolist()

def retrieve(question, k=4):
    r = col.query(query_embeddings=[embed_query(question)], n_results=k)
    return [{"text": d, "source": m["source"], "section": m["section"], "distance": dist}
            for d, m, dist in zip(r["documents"][0], r["metadatas"][0], r["distances"][0])]

PROMPT = """You are an on-call assistant. Answer ONLY using the context below.
Cite sources as [filename > section]. If the context does not contain the answer,
reply exactly: "I couldn't find this in the runbooks."

Context:
{context}

Question: {question}"""

def answer(question, k=4, max_distance=0.6):  # tune max_distance with eval.py
    hits = [h for h in retrieve(question, k) if h["distance"] <= max_distance]
    if not hits:
        return "I couldn't find this in the runbooks.", []
    context = "\n\n---\n\n".join(f"[{h['source']} > {h['section']}]\n{h['text']}" for h in hits)
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    resp = client.models.generate_content(
        model=GEN_MODEL, contents=PROMPT.format(context=context, question=question))
    return resp.text, hits