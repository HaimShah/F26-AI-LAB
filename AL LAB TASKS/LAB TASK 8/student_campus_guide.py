from collections import deque
import re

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
        "response": "Visit the Registration Office for admission and registration help."
    },

    "fees": {
        "keywords": ["fee", "fees", "payment", "challan"],
        "destination": "Finance Office",
        "response": "Visit the Finance Office for fee and payment information."
    },

    "library": {
        "keywords": ["library", "book", "books", "borrow"],
        "destination": "Library",
        "response": "Visit the Library for books and library services."
    },

    "it_support": {
        "keywords": ["wifi", "internet", "password", "computer", "portal"],
        "destination": "IT Support",
        "response": "Visit IT Support for internet and computer problems."
    }
}

def process_query(query):
    query = query.lower()
    query = re.sub(r"[^a-z0-9\s]", "", query)
    tokens = query.split()
    return tokens

def identify_service(tokens):
    for service, details in services.items():
        for keyword in details["keywords"]:
            if keyword in tokens:
                return service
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

def student_campus_guide():

    print("====================================")
    print("       STUDENT CAMPUS GUIDE")
    print("====================================")

    while True:

        query = input("\nEnter your query (or type exit): ")

        if query.lower() == "exit":
            print("Thank you for using Student Campus Guide!")
            break

        tokens = process_query(query)

        print("\nProcessed Tokens:", tokens)

        service = identify_service(tokens)

        if service is None:
            print("Service: Unknown")
            print("Sorry, I could not understand your query.")
            print("Please contact the university Helpdesk.")
            continue

        details = services[service]
        destination = details["destination"]

        route = bfs(campus_graph, "Helpdesk", destination)

        print("Identified Service:", service)
        print("Destination:", destination)

        if route:
            print("Route:", " -> ".join(route))
            print("Response:", details["response"])
        else:
            print("No route found.")

if __name__ == "__main__":
    student_campus_guide()