import re

def word_spans(text):
    return [(m.start(), m.end()) for m in re.finditer(r"\S+", text)]

def windows(text, size=40, overlap=10, offset=0):
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("Require size > 0 and 0 <= overlap < size")

    spans = word_spans(text)
    result = []

    for i in range(0, len(spans), size - overlap):
        j = min(i + size, len(spans))
        result.append((offset + spans[i][0], offset + spans[j - 1][1]))

        if j == len(spans):
            break

    return result

def sentence_chunks(text, size=40):
    if size <= 0:
        raise ValueError("Size must be positive")

    cuts = [0] + [m.end() for m in re.finditer(r"[.!?]\s+", text)] + [len(text)]

    out = []
    pending = None
    count = 0

    for a, b in zip(cuts, cuts[1:]):
        segment = text[a:b]
        n = len(word_spans(segment))

        if n == 0:
            continue

        if n > size:
            if pending is not None:
                out.append(pending)

            out.extend(windows(segment, size, 0, a))
            pending = None
            count = 0

        elif pending is not None and count + n <= size:
            pending = (pending[0], b)
            count += n

        else:
            if pending is not None:
                out.append(pending)

            pending = (a, b)
            count = n

    if pending is not None:
        out.append(pending)

    return out

def make_chunks(docs, strategy):
    result = []

    for doc_id, text in docs.items():
        if strategy == "sentence":
            spans = sentence_chunks(text, size=40)
        else:
            spans = windows(text, size=40, overlap=int(strategy))

        for i, (a, b) in enumerate(spans):
            result.append({
                "id": f"{doc_id}:{strategy}:{i}",
                "doc": doc_id,
                "start": a,
                "end": b,
                "text": text[a:b]
            })

    return result

def compare_chunks(docs):
    strategies = ["0", "10", "sentence"]

    for strategy in strategies:
        chunks = make_chunks(docs, strategy)

        print("\n================================")
        print("STRATEGY:", strategy)
        print("Total chunks:", len(chunks))

        sizes = [len(word_spans(c["text"])) for c in chunks]

        print("Chunk sizes:", sizes)

        if sizes:
            print("Average chunk size:", round(sum(sizes) / len(sizes), 2))

        positions = {}

        for c in chunks:
            for match in re.finditer(r"\S+", c["text"]):
                position = c["start"] + match.start()
                positions.setdefault(c["doc"], []).append(position)

        repeated = sum(
            len(p) - len(set(p))
            for p in positions.values()
        )

        print("Repeated word occurrences:", repeated)

        for doc_id, text in docs.items():
            doc_chunks = [c for c in chunks if c["doc"] == doc_id]

            rule_found = any(
                re.search(r"\bRule\s*:", c["text"], re.I)
                for c in doc_chunks
            )

            exception_found = any(
                re.search(r"\bException\s*:", c["text"], re.I)
                for c in doc_chunks
            )

            same_chunk = any(
                re.search(r"\bRule\s*:", c["text"], re.I)
                and re.search(r"\bException\s*:", c["text"], re.I)
                for c in doc_chunks
            )

            print("\nDocument:", doc_id)
            print("Document chunks:", len(doc_chunks))
            print("Rule found:", rule_found)
            print("Exception found:", exception_found)
            print("Rule and Exception in same chunk:", same_chunk)

            for c in doc_chunks:
                print(
                    c["id"],
                    "| Words:", len(word_spans(c["text"])),
                    "| Start:", c["start"],
                    "| End:", c["end"]
                )
                print("Text:", c["text"])

def run_tests():
    print("\nRUNNING TESTS")

    assert windows("") == []
    print("Empty text test passed.")

    assert windows("short text") == [(0, 10)]
    print("Short document test passed.")

    try:
        windows("a b", size=2, overlap=2)
    except ValueError:
        print("Invalid overlap test passed.")
    else:
        raise AssertionError("Invalid overlap was accepted.")

    long_sentence = " ".join(["word"] * 50) + "."
    chunks = sentence_chunks(long_sentence)

    assert all(
        len(word_spans(long_sentence[a:b])) <= 40
        for a, b in chunks
    )

    print("Long sentence test passed.")

    test_docs = {
        "doc1": "Late work is penalized. Illness extensions require medical evidence."
    }

    for strategy in ["0", "10", "sentence"]:
        chunks = make_chunks(test_docs, strategy)

        for c in chunks:
            assert c["text"] == test_docs[c["doc"]][c["start"]:c["end"]]

    print("Source offset test passed.")
    print("All tests completed successfully.")

def main():
    print("TASK 2: CHUNKING AND COMPARISON")

    run_tests()

    docs = {
        "handbook": "handbook.txt",
        "it_support": "it_support.txt",
        "hr_policy": "hr_policy.txt"
    }

    loaded_docs = {}

    for doc_id, filename in docs.items():
        try:
            with open(filename, "r", encoding="utf-8") as file:
                loaded_docs[doc_id] = file.read()
        except FileNotFoundError:
            print("\nFile not found:", filename)
            print("Make sure all three text files are in the same folder.")
            return

    print("\nDOCUMENT WORD COUNTS")

    for doc_id, text in loaded_docs.items():
        count = len(word_spans(text))
        print(doc_id, ":", count, "words")

        if count < 150 or count > 250:
            print("Warning: Document should contain 150-250 words.")

    compare_chunks(loaded_docs)

    print("\nCOMPARISON COMPLETED!")


if __name__ == "__main__":
    main()
