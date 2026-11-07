import re

def word_spans(text):
    """Returns start and end character offsets for each whitespace-delimited word."""
    return [(m.start(), m.end()) for m in re.finditer(r"\S+", text)]

def windows(text, size=40, overlap=10, offset=0):
    """Implements fixed word-window chunking with configurable size and overlap."""
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("Require size > 0 and 0 <= overlap < size")
    spans = word_spans(text)
    result = []
    for i in range(0, len(spans), size - overlap):
        j = min(i + size, len(spans))
        result.append((offset + spans[i][0], offset + spans[j-1][1]))
        if j == len(spans):
            break
    return result

def sentence_chunks(text, size=40):
    """Implements sentence-aware packing up to a word budget, with fallback windows for long sentences."""
    if size <= 0:
        raise ValueError("size must be positive")
    
    # Split text into sentence boundaries using punctuation followed by whitespace
    cuts = [0] + [m.end() for m in re.finditer(r"[.!?]\s+", text)] + [len(text)]
    out, pending, count = [], None, 0

    for a, b in zip(cuts, cuts[1:]):
        segment = text[a:b]
        n = len(segment.split())
        if not n:
            continue
        if n > size:
            if pending is not None:
                out.append(pending)
            out.extend(windows(segment, size, 0, a))
            pending, count = None, 0
        elif pending is not None and count + n <= size:
            pending, count = (pending[0], b), count + n
        else:
            if pending is not None:
                out.append(pending)
            pending, count = (a, b), n
            
    if pending is not None:
        out.append(pending)
    return out

def make_chunks(docs, strategy):
    """Generates chunk records containing IDs, source references, and exact character offsets."""
    result = []
    for doc_id, text in docs.items():
        if strategy == "sentence":
            spans = sentence_chunks(text, size=40)
        else:
            spans = windows(text, size=40, overlap=int(strategy))
            
        for i, (a, b) in enumerate(spans):
            result.append(dict(
                id=f"{doc_id}:{i}",
                doc=doc_id,
                start=a,
                end=b,
                text=text[a:b]
            ))
    return result

if __name__ == "__main__":
    # --- Edge Case & Unit Tests ---
    print("Running Task 2 Chunking Tests...")
    
    # 1. Empty text test
    assert windows("") == []
    print("✓ Empty text test passed.")

    # 2. Document shorter than budget test
    assert windows("short text") == [(0, 10)]
    print("✓ Short document test passed.")

    # 3. Invalid overlap test (overlap >= size or negative)
    try:
        windows("a b", size=2, overlap=2)
    except ValueError:
        print("✓ Invalid overlap check passed (ValueError raised).")
    else:
        raise AssertionError("Invalid overlap was accepted!")

    # 4. Sentence longer than budget fallback test
    long_sentence = "".join(["word "] * 50) + "."
    assert all(len(long_sentence[a:b].split()) <= 40 for a, b in sentence_chunks(long_sentence))
    print("✓ Long sentence fallback test passed.")

    # 5. Offset integrity check across strategies
    test_docs = {"doc1": "Late work is penalized. Illness extensions require medical evidence."}
    for strategy in ["0", "10", "sentence"]:
        chunks = make_chunks(test_docs, strategy)
        for c in chunks:
            assert c["text"] == test_docs[c["doc"]][c["start"]:c["end"]]
    print("✓ Offset alignment test passed successfully!")