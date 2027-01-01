import re
from collections import deque

campus_graph = {
    "Helpdesk": ["Admin Office", "IT Support", "Library"],
    "Admin Office": ["Helpdesk", "Registration Office", "Finance Office"],
    "IT Support": ["Helpdesk"],
    "Library": ["Helpdesk"],
    "Registration Office": ["Admin Office"],
    "Finance Office": ["Admin Office"]
}

services = {
    "registration": {
        "keywords": ["registration", "admission", "enrollment"],
        "destination": "Registration Office",
        "response": "Visit the Registration Office for registration and admission help."
    },
    "fees": {
        "keywords": ["fee", "fees", "payment", "challan"],
        "destination": "Finance Office",
        "response": "Visit the Finance Office for fee and payment issues."
    },
    "it": {
        "keywords": ["wifi", "internet", "password", "computer", "portal"],
        "destination": "IT Support",
        "response": "Visit IT Support for internet, password and computer problems."
    },
    "library": {
        "keywords": ["library", "book", "books", "borrow"],
        "destination": "Library",
        "response": "Visit the Library for books and library services."
    }
}

def clean_query(query):
    query = query.lower()
    query = re.sub(r"[^a-z0-9\s]", "", query)
    tokens = query.split()
    return tokens

def classify_query(tokens):
    for topic, details in services.items():
        for keyword in details["keywords"]:
            if keyword in tokens:
                return topic
    return None

def bfs(graph, start, goal):
    queue = deque([[start]])
    visited = {start}

    while queue:
        path = queue.popleft()
        current = path[-1]

        if current == goal:
            return path

        for neighbor in graph[current]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(path + [neighbor])

    return None

def campus_helpdesk():
    print("================================")
    print("   CAMPUS HELPDESK ASSISTANT")
    print("================================")

    while True:
        query = input("\nEnter your query (or type exit): ")

        if query.lower() == "exit":
            print("Thank you for using Campus Helpdesk!")
            break

        tokens = clean_query(query)
        print("\nCleaned Tokens:", tokens)

        topic = classify_query(tokens)

        if topic is None:
            print("Service: Unknown")
            print("Sorry, I could not understand your query.")
            print("Please contact the university helpdesk.")
            continue

        details = services[topic]
        destination = details["destination"]

        route = bfs(campus_graph, "Helpdesk", destination)

        print("Identified Topic:", topic)
        print("Destination:", destination)

        if route:
            print("Route:", " -> ".join(route))
            print("Response:", details["response"])
        else:
            print("No route found.")

if __name__ == "__main__":
    campus_helpdesk()