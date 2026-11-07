from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

faq_data = [
    {
        "question": "What is the tuition fee for the semester?",
        "answer": "The semester tuition fee is $1,500.",
        "source": "Student Handbook 2026"
    },
    {
        "question": "How can I reset my portal password?",
        "answer": "Click Forgot Password on the login page.",
        "source": "IT Services FAQ Portal"
    },
    {
        "question": "What is the library operating schedule?",
        "answer": "Library is open from 8 AM to 10 PM on weekdays and 10 AM to 6 PM on weekends.",
        "source": "Campus Library Guidelines"
    },
    {
        "question": "How do I apply for a parking permit?",
        "answer": "Apply online through the campus safety portal.",
        "source": "Parking Services Manual"
    }
]

questions = [item["question"] for item in faq_data]

vectorizer = TfidfVectorizer()
tfidf_matrix = vectorizer.fit_transform(questions)

def chatbot(user_query):
    print(f"\nUser Query: {user_query}")
    
    if not user_query.strip():
        print("Status: Please enter a valid question.")
        print("-" * 50)
        return

    query_vector = vectorizer.transform([user_query])
    scores = cosine_similarity(query_vector, tfidf_matrix)

    best_match = scores.argmax()
    score = scores[0, best_match]

    if score >= 0.85:
        print("Status: Exact Answer (Score: {:.2f})".format(score))
        print("Answer:", faq_data[best_match]["answer"])
        print("Source:", faq_data[best_match]["source"])

    elif score >= 0.30:
        print("Status: Suggestion Response (Score: {:.2f})".format(score))
        print("Did you mean:", faq_data[best_match]["question"])
        print("Answer:", faq_data[best_match]["answer"])
        print("Source:", faq_data[best_match]["source"])

    else:
        print("Status: Unsupported Input")
        print("Sorry, answer not found.")
        
    print("-" * 50)

print("=== FAQ CHATBOT ===")

# Test Cases
chatbot("What is the library operating schedule?")
chatbot("library timings?")
chatbot("What is the capital of Mars?")
chatbot("")  # Empty input test