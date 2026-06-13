from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import httpx
import random
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ExplainRequest(BaseModel):
    text: str
    subject: str
    level: int
    context: str = ""
    is_quiz: bool = False
    num_questions: int = 5

class PYQRequest(BaseModel):
    subject: str
    topic: str = ""
    count: int = 10

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# ============ COMPLETE PYQ DATABASE ============
PYQ_DATABASE = {
    "DBMS": {
        "important": [
            {"q": "What is normalization? Explain 1NF, 2NF, 3NF with examples.", "marks": 10, "year": "2023"},
            {"q": "Explain ACID properties in DBMS.", "marks": 8, "year": "2022"},
            {"q": "What are the differences between SQL and NoSQL?", "marks": 6, "year": "2023"},
            {"q": "Explain ER model with example.", "marks": 10, "year": "2021"},
            {"q": "What is transaction management? Explain states.", "marks": 8, "year": "2022"},
            {"q": "Explain different types of JOINs in SQL.", "marks": 10, "year": "2023"},
            {"q": "What is indexing? Explain B+ tree.", "marks": 8, "year": "2021"},
            {"q": "Explain concurrency control protocols.", "marks": 10, "year": "2022"}
        ],
        "pyqs": [
            {"q": "Design a library management system database.", "year": "2023"},
            {"q": "Explain deadlock detection in DBMS.", "year": "2022"},
            {"q": "What are database anomalies?", "year": "2023"},
            {"q": "Centralized vs distributed database.", "year": "2021"},
            {"q": "Explain query optimization techniques.", "year": "2022"}
        ]
    },
    "DSA": {
        "important": [
            {"q": "Explain time and space complexity with examples.", "marks": 6, "year": "2023"},
            {"q": "Implement and explain Quick Sort.", "marks": 10, "year": "2022"},
            {"q": "What is a linked list? Explain operations.", "marks": 10, "year": "2023"},
            {"q": "Explain stack and queue with real-life examples.", "marks": 8, "year": "2021"},
            {"q": "What are hash tables? Explain collision resolution.", "marks": 8, "year": "2022"},
            {"q": "Explain tree traversals (Inorder, Preorder, Postorder).", "marks": 8, "year": "2023"},
            {"q": "What is dynamic programming? Explain with Fibonacci.", "marks": 8, "year": "2022"},
            {"q": "Explain BFS and DFS graph algorithms.", "marks": 10, "year": "2023"}
        ],
        "pyqs": [
            {"q": "Detect cycle in a linked list.", "year": "2023"},
            {"q": "Compare merge sort and quick sort.", "year": "2022"},
            {"q": "What is AVL tree? Explain rotations.", "year": "2023"},
            {"q": "Explain Dijkstra's shortest path algorithm.", "year": "2021"},
            {"q": "Implement binary search tree operations.", "year": "2022"}
        ]
    },
    "AI_ML": {
        "important": [
            {"q": "Difference between AI, ML, and Deep Learning.", "marks": 6, "year": "2023"},
            {"q": "Explain supervised, unsupervised, reinforcement learning.", "marks": 8, "year": "2022"},
            {"q": "What is linear regression? Explain with example.", "marks": 8, "year": "2023"},
            {"q": "Explain neural network working.", "marks": 10, "year": "2022"},
            {"q": "What is overfitting and how to prevent it?", "marks": 6, "year": "2023"},
            {"q": "Explain decision tree algorithm.", "marks": 8, "year": "2022"},
            {"q": "KNN vs K-Means clustering.", "marks": 8, "year": "2023"},
            {"q": "Explain bias-variance tradeoff.", "marks": 8, "year": "2022"}
        ],
        "pyqs": [
            {"q": "Implement linear regression on a dataset.", "year": "2023"},
            {"q": "Explain backpropagation in neural networks.", "year": "2022"},
            {"q": "Compare activation functions: ReLU, Sigmoid, Tanh.", "year": "2023"},
            {"q": "Explain confusion matrix and metrics.", "year": "2022"},
            {"q": "Implement a simple CNN for image classification.", "year": "2023"}
        ]
    },
    "CN": {
        "important": [
            {"q": "Explain OSI and TCP/IP models with layers.", "marks": 10, "year": "2023"},
            {"q": "What is TCP three-way handshake?", "marks": 6, "year": "2022"},
            {"q": "Explain IP addressing and subnetting.", "marks": 8, "year": "2023"},
            {"q": "Differences between TCP and UDP.", "marks": 6, "year": "2022"},
            {"q": "Explain DNS and how it works.", "marks": 8, "year": "2023"},
            {"q": "What is HTTP/HTTPS? Explain request-response.", "marks": 6, "year": "2022"},
            {"q": "Explain routing algorithms: RIP, OSPF, BGP.", "marks": 10, "year": "2023"},
            {"q": "What is congestion control in TCP?", "marks": 8, "year": "2022"}
        ],
        "pyqs": [
            {"q": "Calculate subnet mask for given IP range.", "year": "2023"},
            {"q": "Explain CSMA/CD protocol.", "year": "2022"},
            {"q": "Difference between hub, switch, and router.", "year": "2023"},
            {"q": "Explain CRC and checksum error detection.", "year": "2022"},
            {"q": "Design a client-server chat application using sockets.", "year": "2023"}
        ]
    },
    "OS": {
        "important": [
            {"q": "What are the different states of a process?", "marks": 6, "year": "2023"},
            {"q": "Explain CPU scheduling algorithms.", "marks": 10, "year": "2022"},
            {"q": "What is paging and segmentation?", "marks": 8, "year": "2023"},
            {"q": "Explain deadlock and conditions.", "marks": 8, "year": "2022"},
            {"q": "Difference between process and thread?", "marks": 6, "year": "2023"},
            {"q": "Explain semaphores and mutex.", "marks": 8, "year": "2022"},
            {"q": "What is virtual memory? Explain page replacement.", "marks": 10, "year": "2023"},
            {"q": "Explain file system implementation.", "marks": 8, "year": "2022"}
        ],
        "pyqs": [
            {"q": "Calculate average waiting time using Round Robin.", "year": "2023"},
            {"q": "Explain banker's algorithm for deadlock avoidance.", "year": "2022"},
            {"q": "What is thrashing? How to prevent?", "year": "2023"},
            {"q": "Implement producer-consumer using semaphores.", "year": "2022"},
            {"q": "Explain disk scheduling algorithms.", "year": "2023"}
        ]
    },
    "IOT": {
        "important": [
            {"q": "What is IoT? Explain architecture.", "marks": 8, "year": "2023"},
            {"q": "Explain MQTT protocol and components.", "marks": 8, "year": "2022"},
            {"q": "What are different IoT communication protocols?", "marks": 6, "year": "2023"},
            {"q": "Explain sensors and actuators with examples.", "marks": 6, "year": "2022"},
            {"q": "What is cloud computing in IoT?", "marks": 8, "year": "2023"},
            {"q": "Explain edge vs fog computing.", "marks": 6, "year": "2022"},
            {"q": "What are security challenges in IoT?", "marks": 8, "year": "2023"},
            {"q": "Design a smart home system using IoT.", "marks": 10, "year": "2022"}
        ],
        "pyqs": [
            {"q": "Write Arduino code to read temperature from sensor.", "year": "2023"},
            {"q": "Explain CoAP protocol and use cases.", "year": "2022"},
            {"q": "What are IoT cloud platforms? Explain AWS IoT.", "year": "2023"},
            {"q": "Design IoT-based air quality monitoring system.", "year": "2022"},
            {"q": "Explain blockchain integration with IoT.", "year": "2023"}
        ]
    }
}

# ============ MCQ BANK ============
def get_mcq_bank(topic, num_questions):
    topic_lower = topic.lower()
    
    banks = {
        "array": [
            {"question": "What is the time complexity of accessing an element in an array by index?", "options": ["A) O(1)", "B) O(n)", "C) O(log n)", "D) O(n²)"], "correct": "A", "explanation": "Arrays provide constant-time O(1) access because the memory address is calculated directly."},
            {"question": "What is the index of the first element in most programming languages?", "options": ["A) 1", "B) 0", "C) -1", "D) Depends on the language"], "correct": "B", "explanation": "Most languages use 0-based indexing, so the first element is at index 0."},
            {"question": "What happens when you insert an element at the beginning of an array?", "options": ["A) All elements shift right", "B) Only the first element changes", "C) Nothing happens", "D) The array shrinks"], "correct": "A", "explanation": "Inserting at the beginning requires shifting all elements right, making it O(n)."},
            {"question": "Which of the following is a disadvantage of arrays?", "options": ["A) Fixed size", "B) Slow access time", "C) Cannot store different types", "D) Uses too much memory"], "correct": "A", "explanation": "Static arrays have fixed size that cannot change at runtime."},
            {"question": "What does 'contiguous memory' mean for arrays?", "options": ["A) Elements are stored in random locations", "B) Elements are stored next to each other in memory", "C) Elements are stored in different memory segments", "D) Elements are compressed in memory"], "correct": "B", "explanation": "Contiguous means elements occupy consecutive memory addresses."}
        ],
        "linkedlist": [
            {"question": "What is the time complexity of searching for an element in a linked list?", "options": ["A) O(1)", "B) O(n)", "C) O(log n)", "D) O(n²)"], "correct": "B", "explanation": "Linked lists require traversing from head to find elements, O(n) worst case."},
            {"question": "What does each node in a linked list contain?", "options": ["A) Only data", "B) Only a pointer", "C) Data and a pointer", "D) Two pointers only"], "correct": "C", "explanation": "Each node contains data and a pointer/reference to the next node."},
            {"question": "What is a major advantage of linked lists over arrays?", "options": ["A) Faster random access", "B) Constant-time insertion at any point", "C) Uses less memory", "D) Better cache performance"], "correct": "B", "explanation": "Linked lists allow O(1) insertion/deletion if you have a reference to the node."},
            {"question": "In a singly linked list, how do you traverse to the last node?", "options": ["A) Jump directly using index", "B) Follow next pointers from head", "C) Use a hash table", "D) It's stored separately"], "correct": "B", "explanation": "You must start at head and follow next pointers sequentially."},
            {"question": "What is a disadvantage of linked lists compared to arrays?", "options": ["A) Cannot grow dynamically", "B) Poor cache locality", "C) Cannot store different data types", "D) No dynamic memory allocation"], "correct": "B", "explanation": "Nodes are scattered in memory, causing frequent cache misses."}
        ],
        "stack": [
            {"question": "What is the main characteristic of a stack data structure?", "options": ["A) FIFO (First In First Out)", "B) LIFO (Last In First Out)", "C) Random access", "D) Sorted order"], "correct": "B", "explanation": "Stack follows LIFO principle - last element added is first removed."},
            {"question": "What is the time complexity of push() operation in a stack?", "options": ["A) O(1)", "B) O(n)", "C) O(log n)", "D) O(n²)"], "correct": "A", "explanation": "Push operation typically takes constant time O(1)."},
            {"question": "What is the primary operation to remove an element from a stack?", "options": ["A) push", "B) pop", "C) peek", "D) enqueue"], "correct": "B", "explanation": "Pop removes and returns the top element from the stack."},
            {"question": "Which traversal uses a stack data structure?", "options": ["A) Level order traversal", "B) Breadth First Search", "C) Depth First Search", "D) Linear search"], "correct": "C", "explanation": "DFS uses a stack (or recursion) for backtracking."}
        ],
        "default": [
            {"question": "What is the best way to understand this concept?", "options": ["A) Memorize definitions", "B) Practice with examples", "C) Only read theory", "D) Skip it"], "correct": "B", "explanation": "Hands-on practice helps reinforce understanding."},
            {"question": "Which learning approach is most effective?", "options": ["A) Passive reading", "B) Active problem-solving", "C) Watching videos only", "D) Memorizing without understanding"], "correct": "B", "explanation": "Active engagement helps retain information better."}
        ]
    }
    
    if "array" in topic_lower:
        bank = banks["array"]
    elif "linked" in topic_lower or "list" in topic_lower:
        bank = banks["linkedlist"]
    elif "stack" in topic_lower:
        bank = banks["stack"]
    else:
        bank = banks["default"]
    
    return bank[:min(num_questions, len(bank))]

async def call_groq(prompt):
    if not GROQ_API_KEY:
        return None
    
    try:
        async with httpx.AsyncClient(timeout=45.0) as client:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"},
                json={
                    "model": "llama-3.3-70b-versatile",
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 2000,
                    "temperature": 0.3
                }
            )
            if response.status_code == 200:
                return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"Groq error: {e}")
    return None

def generate_fallback_explanation(text, level, subject):
    level_text = "beginner" if level <= 3 else "intermediate" if level <= 7 else "advanced"
    return f"""1. WHAT THIS IS ACTUALLY SAYING:
{text[:200]}...

2. WHY IT MATTERS:
This concept is fundamental to {subject}.

3. DETAILED EXPLANATION ({level_text} level):
{text[:250]}

4. COMMON MISUNDERSTANDINGS:
Review the fundamentals of this topic.

5. QUICK CHECK QUESTION:
Can you explain this concept in your own words?"""

@app.post("/explain")
async def explain(request: ExplainRequest):
    if request.is_quiz:
        mcq_questions = get_mcq_bank(request.text, request.num_questions)
        formatted_response = ""
        for i, q in enumerate(mcq_questions, 1):
            formatted_response += f"QUESTION {i}: {q['question']}\n"
            for opt in q['options']:
                formatted_response += f"{opt}\n"
            formatted_response += f"ANSWER: {q['correct']}\n"
            formatted_response += f"EXPLANATION: {q['explanation']}\n\n"
        return {"explanation": formatted_response, "is_quiz": True}
    
    prompt = f"""Student question: {request.text}
Subject: {request.subject}
Level: {request.level}/10 (1=beginner, 10=expert)
Context: {request.context or "None"}

Provide a 5-part explanation:
1. WHAT THIS IS ACTUALLY SAYING (plain language)
2. WHY IT MATTERS (real-world connection)
3. DETAILED EXPLANATION (calibrated to level {request.level}/10)
4. COMMON MISUNDERSTANDINGS
5. QUICK CHECK QUESTION

Rules: Be direct. No filler. No AI mentions."""
    
    ai_response = await call_groq(prompt)
    if ai_response:
        return {"explanation": ai_response}
    
    return {"explanation": generate_fallback_explanation(request.text, request.level, request.subject)}

@app.post("/pyqs")
async def get_pyqs(request: PYQRequest):
    subject_upper = request.subject.upper()
    if subject_upper not in PYQ_DATABASE:
        return {"error": f"Subject not found", "available": list(PYQ_DATABASE.keys())}
    
    data = PYQ_DATABASE[subject_upper]
    all_questions = data["important"] + data["pyqs"]
    
    if request.topic:
        topic_questions = [q for q in all_questions if request.topic.lower() in q["q"].lower()]
        all_questions = topic_questions if topic_questions else all_questions
    
    selected = random.sample(all_questions, min(request.count, len(all_questions)))
    return {"subject": subject_upper, "questions": selected, "total": len(all_questions)}

@app.get("/subjects")
async def get_subjects():
    return {"subjects": list(PYQ_DATABASE.keys())}

@app.get("/")
async def root():
    return {"message": "ContextCrash Complete", "features": ["AI", "PYQs", "MCQ"], "groq_configured": bool(GROQ_API_KEY)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)