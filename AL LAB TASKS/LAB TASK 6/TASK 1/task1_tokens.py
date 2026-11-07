import re

sentences = [
    "Hello... world!??,,",
    "I don't like errors!",
    "My email is student@gmail.com",
    "My course code is CS4944.",
    "",
    "السلام علیکم! apa kaise hain?"
]

print("=== PART 1: WHITESPACE VS UNICODE REGEX TOKENIZATION ===\n")

for i, sentence in enumerate(sentences, 1):
    print(f"--- Input {i} ---")
    print("Original Text:", repr(sentence))

    whitespace_tokens = sentence.split()
    print("Whitespace Tokens:", whitespace_tokens)
    print("Whitespace Count :", len(whitespace_tokens))

    regex_tokens = re.findall(r'\w+', sentence, flags=re.UNICODE)
    print("Regex Tokens     :", regex_tokens)
    print("Regex Count      :", len(regex_tokens))
    print()

print("=" * 60)
print("=== MODEL TOKENIZER DEMO (Subword Tokenization) ===")
print("=" * 60)

english_examples = [
    "I don't like errors!",
    "My email is student@gmail.com"
]

demo_model_output = {
    "I don't like errors!": ["i", "don", "'", "t", "like", "errors", "!"],
    "My email is student@gmail.com": ["my", "email", "is", "student", "@", "gmail", ".", "com"]
}

for text, tokens in demo_model_output.items():
    print(f"\nText: {repr(text)}")
    print("Model Tokens (Subword/WordPiece):", tokens)
    print("Model Count                     :", len(tokens))