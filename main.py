

from fasthtml.common import *
import sqlite3

app, rt = fast_app()

# Database
def create_database():
    conn = sqlite3.connect("interview.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            category TEXT,
            question TEXT,
            answer TEXT,
            score INTEGER,
            strengths TEXT,
            weaknesses TEXT,
            suggestions TEXT
        )
    """)
    conn.commit()
    conn.close()


create_database()

# Interview questions
questions = {
    "Technical": "What is Python, and what are its main features?",
    "HR": "Tell me about yourself.",
    "Aptitude": "A train travels 120 km in 2 hours. What is its average speed?"
}


# Evaluate the answer
def evaluate_answer(answer, category):
    words = answer.split()
    word_count = len(words)

    score = 0
    strengths = []
    weaknesses = []
    suggestions = []

    # Answer length evaluation
    if word_count >= 40:
        score += 40
        strengths.append("You provided a detailed answer.")
    elif word_count >= 20:
        score += 25
        strengths.append("You explained your answer to some extent.")
        weaknesses.append("Your answer could include more details.")
    else:
        score += 10
        weaknesses.append("Your answer is too short.")

    # Keyword evaluation
    keywords = {
        "Technical": ["programming", "language", "code", "software",
                      "interpreted", "features", "object"],
        "HR": ["name", "education", "skills", "experience",
               "strength", "goal", "interested"],
        "Aptitude": ["speed", "distance", "time", "formula",
                     "km", "hour"]
    }

    answer_lower = answer.lower()
    matched = [word for word in keywords[category]
               if word in answer_lower]

    score += min(len(matched) * 10, 40)

    if matched:
        strengths.append("You included relevant keywords.")
    else:
        weaknesses.append("Your answer is missing important keywords.")

    # Communication evaluation
    if word_count >= 20 and "." in answer:
        score += 20
        strengths.append("Your answer has some explanation and structure.")
    else:
        weaknesses.append("Try to organize your answer into clear sentences.")

    score = min(score, 100)

    if not weaknesses:
        weaknesses.append("No major weakness detected by this basic review.")

    suggestions.append("Explain your points with clear examples.")
    suggestions.append("Use simple and professional language.")
    suggestions.append("Avoid very short or incomplete answers.")
    suggestions.append("Practice speaking your answer confidently.")

    if word_count < 20:
        suggestions.append("Try writing at least 3 to 5 complete sentences.")

    if not matched:
        suggestions.append("Include important concepts related to the question.")

    return score, strengths, weaknesses, suggestions


# Home page
@rt("/")
def home():
    return Titled(
        "Interview Practice Coach",
        Main(
            H1("Interview Practice Coach"),
            P("Practice interview questions and improve your performance."),
            Form(
                Label("Enter your name"),
                Input(name="name", placeholder="Your name", required=True),
                Label("Choose interview category"),
                Select(
                    Option("Technical", value="Technical"),
                    Option("HR", value="HR"),
                    Option("Aptitude", value="Aptitude"),
                    name="category"
                ),
                Button("Start Interview", type="submit"),
                action="/question",
                method="post"
            )
        )
    )


# Display interview question
@rt("/question", methods=["POST"])
def question(name: str, category: str):
    question_text = questions[category]

    return Titled(
        "Interview Question",
        Main(
            H1("Your Interview Question"),
            P(f"Hello, {name}!"),
            P(f"Category: {category}"),
            H3(question_text),
            Form(
                Input(type="hidden", name="name", value=name),
                Input(type="hidden", name="category", value=category),
                Label("Write your answer below:"),
                Textarea(
                    name="answer",
                    placeholder="Type your answer here...",
                    required=True,
                    rows=7
                ),
                Button("Submit Answer", type="submit"),
                action="/review",
                method="post"
            )
        )
    )


# Performance review page
@rt("/review", methods=["POST"])
def review(name: str, category: str, answer: str):
    question_text = questions[category]

    score, strengths, weaknesses, suggestions = evaluate_answer(
        answer, category
    )

    if score >= 80:
        performance = "Excellent Performance"
    elif score >= 60:
        performance = "Good Performance"
    elif score >= 40:
        performance = "Average Performance"
    else:
        performance = "Needs Improvement"

    # Save result in database
    conn = sqlite3.connect("interview.db")
    conn.execute("""
        INSERT INTO results
        (name, category, question, answer, score,
         strengths, weaknesses, suggestions)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name, category, question_text, answer, score,
        "; ".join(strengths),
        "; ".join(weaknesses),
        "; ".join(suggestions)
    ))
    conn.commit()
    conn.close()

    return Titled(
        "Your Performance Review",
        Main(
            H1("Your Performance Review"),
            H2(f"Well done, {name}!"),
            H3("Interview Result"),
            P(f"Category: {category}"),
            P(f"Question: {question_text}"),
            H2(f"Your Score: {score}/100"),
            H3(performance),

            H3("Your Answer"),
            P(answer),

            H3("Your Strengths"),
            Ul(*[Li(item) for item in strengths]),

            H3("Your Weaknesses"),
            Ul(*[Li(item) for item in weaknesses]),

            H3("Improvement Suggestions"),
            Ul(*[Li(item) for item in suggestions]),

            A("Practice Again", href="/"),
            style="padding: 20px;"
        )
    )


serve()
