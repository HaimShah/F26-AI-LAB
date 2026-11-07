from task2_chunks import make_chunks
from lab6_search import Retriever, show_hits

files = {
    "handbook": "handbook.txt",
    "it_support": "it_support.txt",
    "hr_policy": "hr_policy.txt"
}

docs = {}

for doc_id, filename in files.items():
    with open(filename, "r", encoding="utf-8") as file:
        docs[doc_id] = file.read()

queries = [
    "How can I regain access to my account?",
    "What should I do if I need more time for an assignment?",
    "What are the rules for working remotely?"
]

records = make_chunks(docs, "sentence")

for query in queries:
    print("\nQuery:", query)

    for backend in ["tfidf", "embedding"]:
        print("\nBackend:", backend)

        engine = Retriever(records, backend)
        hits = engine.search(query, k=3)

        show_hits(hits)
