# app.py
"""
Minimal text-only interview prototype.
Run with: python app.py
Place an optional resume in 'resume.txt' (plain text) to get tailored questions.
"""

import os, json, time

# simple skill buckets to create role-specific questions
SKILL_KEYWORDS = {
    "python": ["python", "pandas", "numpy", "opencv", "fastapi", "flask", "django", "pytest", "scikit", "matplotlib"],
    "javascript": ["javascript", "react", "node", "express", "typescript", "vue", "angular", "next.js", "webpack", "npm"],
    "ml": ["machine learning", "scikit", "tensorflow", "pytorch", "xgboost", "keras", "neural network", "deep learning", "ai", "model"],
    "cloud": ["aws", "azure", "gcp", "docker", "kubernetes", "jenkins", "ci/cd", "devops", "terraform", "ansible"],
    "data": ["sql", "etl", "airflow", "power bi", "tableau", "database", "postgresql", "mysql", "mongodb", "nosql"],
    "backend": ["api", "rest", "graphql", "microservices", "backend", "server", "fastapi", "flask", "django", "spring"],
    "frontend": ["html", "css", "react", "vue", "angular", "frontend", "ui", "ux", "responsive", "bootstrap"],
    "java": ["java", "spring", "spring boot", "hibernate", "maven", "gradle", "junit"],
    "dotnet": ["c#", ".net", "asp.net", "entity framework", "linq"],
}

GENERIC_QUESTIONS = [
    "Tell me about yourself.",
    "Walk me through a recent project you're proud of.",
    "Describe a time you handled pressure or a tight deadline.",
    "What's a weakness you're actively improving?",
    "Do you have any questions for us?"
]

def load_resume_text(path="resume.txt"):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read().lower()
    else:
        print("Note: no resume.txt found in this folder — continuing with generic questions.")
        return ""

def build_questions(job_role: str, resume_text: str):
    qs = []
    role = (job_role or "").lower()
    resume_lower = (resume_text or "").lower()
    
    # Role-specific opening questions
    qs.append(f"Why are you a good fit for the {job_role} role?")
    qs.append(f"What impact would you aim to make in your first 90 days as a {job_role}?")
    
    # DEBUG: Track which skills are found
    detected_skills = []

    for bucket, kws in SKILL_KEYWORDS.items():
        # Check if ANY keyword from this bucket exists in resume OR if bucket name is in role
        skill_found = any(k in resume_lower for k in kws)
        role_match = bucket in role
        
        if skill_found or role_match:
            detected_skills.append(bucket)
            if bucket == "python":
                qs += [
                    "What's the difference between a list and a tuple in Python?",
                    "Explain a time you optimized Python code for speed or memory.",
                    "How do you handle errors and exceptions in Python?",
                ]
            elif bucket == "javascript":
                qs += [
                    "Explain the event loop and async/await in JavaScript.",
                    "How would you optimize a React component that's re-rendering too often?",
                    "What are closures in JavaScript and when would you use them?",
                ]
            elif bucket == "ml":
                qs += [
                    "How do you prevent overfitting? Give practical techniques.",
                    "Walk me through training/validating a model you deployed.",
                    "Explain the difference between supervised and unsupervised learning.",
                ]
            elif bucket == "cloud":
                qs += [
                    "Design a simple, scalable deployment for a web API on cloud.",
                    "How do you secure secrets and configs across environments?",
                    "Explain the benefits of containerization with Docker.",
                ]
            elif bucket == "data":
                qs += [
                    "Explain your approach to designing a reliable ETL pipeline.",
                    "How do you choose between indexes vs. denormalization in SQL?",
                    "What's your experience with data warehousing solutions?",
                ]
            elif bucket == "backend":
                qs += [
                    "How do you design RESTful APIs? What are best practices?",
                    "Explain the differences between monolithic and microservices architecture.",
                    "How do you handle authentication and authorization in backend systems?",
                ]
            elif bucket == "frontend":
                qs += [
                    "How do you optimize frontend performance?",
                    "Explain the virtual DOM and how React uses it.",
                    "What's your approach to responsive web design?",
                ]
            elif bucket == "java":
                qs += [
                    "Explain the difference between JDK, JRE, and JVM.",
                    "What are your experiences with Spring Boot?",
                    "How do you handle multithreading in Java?",
                ]
            elif bucket == "dotnet":
                qs += [
                    "Explain dependency injection in ASP.NET Core.",
                    "What's your experience with Entity Framework?",
                    "How do you handle async/await in C#?",
                ]
    
    print(f"🔍 Detected skills: {detected_skills if detected_skills else 'None - using generic questions'}")
    
    qs += GENERIC_QUESTIONS
    # preserve order, remove duplicates
    seen = set(); out = []
    for q in qs:
        if q not in seen:
            out.append(q); seen.add(q)
    
    print(f"📊 Total questions generated: {len(out)}")
    return out

def main():
    print("\n=== Minimal Interview Prototype ===\n")
    resume_text = load_resume_text()
    job_role = input("Enter target job role (e.g., 'Python Developer') [press Enter for 'Software Engineer']: ").strip() or "Software Engineer"
    questions = build_questions(job_role, resume_text)
    print(f"\nLoaded {len(questions)} questions. Type ':q' at any time to quit and save.\n")

    answers = []
    start_time = time.time()

    for idx, q in enumerate(questions, start=1):
        print(f"[{idx}/{len(questions)}] {q}")
        print("Type your answer and press Enter (or ':q' to quit):")
        a = input("> ").strip()
        if a.lower() in (":q", "q", "quit", "exit"):
            print("Ending session early and saving responses...\n")
            break
        elapsed = time.time() - start_time
        answers.append({
            "question": q,
            "answer": a if a else None,
            "word_count": len(a.split()),
            "elapsed_since_start_s": round(elapsed, 2)
        })

    # summary
    print("\n=== Session Summary ===")
    for i, rec in enumerate(answers, 1):
        print(f"{i:02d}. {rec['question']}")
        print(f"    Answer words: {rec['word_count']}  (time: {rec['elapsed_since_start_s']}s)")

    # save JSON
    out = {
        "job_role": job_role,
        "resume_present": bool(resume_text),
        "started_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "answers": answers
    }
    with open("interview_results.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print("\nSaved interview_results.json in current folder.")
    print("Tip: next we can add audio recording (speech-to-text) and webcam metrics. Say 'next' when you're ready.\n")

if __name__ == "__main__":
    main()
