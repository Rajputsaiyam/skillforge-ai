with open("generate_report.py", "r", encoding="utf-8") as f:
    content = f.read()

# Let's see how the cover-page and viva-speech-box are structured
old_speech_box = """    <!-- VIVA INTRODUCTION SPEECH -->
    <div class="viva-speech-box">
      <div class="viva-speech-title">
        <span>🎙️</span> What to Say in the First 60 Seconds of Your Viva (Ready-to-Speak Introduction)
      </div>
      <div class="viva-speech-text">
        "Good morning respected external examiners and professors. Today, I am presenting <strong>SkillForge AI</strong>. It is a complete, AI-powered platform designed to help students and job seekers get hired faster. <br><br>
        Most students face two big problems: first, their resumes get silently rejected by company ATS software; second, they do not know what exact technical skills they are missing for their dream jobs. <br><br>
        SkillForge AI solves this by combining <strong>five real AI technologies</strong>: (1) <strong>Sentence-BERT</strong> for semantic resume-to-job matching, (2) <strong>BERT-NER</strong> for extracting details from resumes, (3) a <strong>5-Factor ATS Scoring Engine</strong> that turns weak resume bullets into strong Google X-Y-Z achievements, (4) <strong>Flan-T5 and Gemini</strong> for dynamic quiz generation and personalized study roadmaps, and (5) <strong>BlazeFace Computer Vision</strong> running directly in the browser to proctor technical tests with the webcam. <br><br>
        Everything is built cleanly using <strong>React 18</strong> on the frontend, <strong>Node.js and Express</strong> for the backend API, <strong>MongoDB Atlas</strong> for data storage, and a separate <strong>Python FastAPI</strong> microservice for running our machine learning models."
      </div>
    </div>"""

new_speech_box = """    <!-- INTERACTIVE VIVA INTRODUCTION IN LAYMAN'S TERMS -->
    <div class="viva-speech-box">
      <div class="viva-speech-title">
        <span>🎙️</span> How to Hook Your Examiner in the First 60 Seconds (Interactive Layman Pitch)
      </div>
      <div class="viva-speech-text">
        "Good morning respected professors. Let me begin with a striking reality: <strong>over 75% of student resumes are rejected by automated company software before a human recruiter ever sees them</strong>. Even worse, students apply to dozens of jobs online with zero feedback, never knowing which exact skills they are missing. <br><br>
        To solve this, I built <strong>SkillForge AI</strong>. Think of it as a <strong>complete personal career cockpit</strong> that acts as a 24/7 personal recruiter, career coach, and technical examiner. Instead of relying on rigid keyword searches or generic chatbot advice, our platform does five real things in plain terms:
        <br><br>
        <strong>1. Contextual Meaning Matching (Semantic Search):</strong> Just like Google understands search intent, our system understands the true meaning of your experience. If a job requisition asks for <em>'RESTful API development'</em> and your resume says <em>'built backend web services'</em>, our system connects them as a match &mdash; even without identical keywords.
        <br>
        <strong>2. Automated Resume Auditor &amp; Fixer:</strong> It scores resumes out of 100 points across 5 dimensions and automatically rewrites passive bullet points into quantified, Google-standard accomplishments (<em>Accomplished [X], measured by [Y], by doing [Z]</em>).
        <br>
        <strong>3. Visual Skill Roadmap:</strong> It maps your skills on an interactive dependency graph (like a skill tree in a game) to show you exactly what to learn next to qualify for roles like Full Stack Developer or DevOps Engineer.
        <br>
        <strong>4. On-Demand Practical Exams:</strong> It creates personalized technical quizzes and micro-lessons on the fly to test real ability, rather than using a stale question bank.
        <br>
        <strong>5. Privacy-First Webcam Proctor:</strong> During tests, the candidate's laptop webcam checks for centered presence and prevents cheating directly inside the browser &mdash; with zero video ever uploaded to any server.
        <br><br>
        Under the hood, these capabilities run on a high-speed three-tier architecture: <strong>React</strong> on the client, <strong>Node.js</strong> for API business logic, <strong>MongoDB</strong> for data, and an isolated <strong>Python microservice</strong> that executes our deep learning models locally."
      </div>
    </div>"""

if old_speech_box in content:
    content = content.replace(old_speech_box, new_speech_box)
    print("Replaced speech box successfully!")
else:
    print("Exact match not found, checking substring...")

with open("generate_report.py", "w", encoding="utf-8") as f:
    f.write(content)
