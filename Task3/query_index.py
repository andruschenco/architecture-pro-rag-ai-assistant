# query_index.py
import time
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

def load_index():
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    return FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)

def search_examples():
    vectorstore = load_index()

    queries = [
        "Who is Kaelen Starweaver?",
        "Who is Luke Skywalker?",
        "What is the plot of 'The Lord of the Rings'?",
        "What is the Aura?",
        "Where is the planet Dunehold located?",
        "Who destroyed the Oblivion Orb?"
    ]

    for q in queries:
        print(f"\n=== Запрос: {q} ===")
        results = vectorstore.similarity_search_with_score(q, k=2)
        for i, (doc, score) in enumerate(results, 1):
            print(f"\n--- Результат {i} (score: {score:.4f}) ---")
            print(f"Источник: {doc.metadata.get('source', 'unknown')}")
            print(f"Текст: {doc.page_content[:300]}...")
        print("-" * 50)

if __name__ == "__main__":
    search_examples()