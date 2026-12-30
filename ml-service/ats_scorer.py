"""
SkillForge AI — Dedicated ATS Score Checker Model & Engine
-----------------------------------------------------------
Simulates modern enterprise Applicant Tracking Systems (Workday, Greenhouse, Taleo, Lever, iCIMS).

Evaluates resumes across 5 rigorous dimensions:
  1. Parseability & Formatting (20%) — contact info, standard section headers, clean text density.
  2. Quantifiable Impact & Metrics (25%) — Google X-Y-Z formula, %, $, metric scale indicators.
  3. Action Verb Competency (20%) — high-impact executive verbs vs passive duty phrases.
  4. Role & Keyword Relevance (25%) — dense semantic similarity (Sentence-BERT) + tech taxonomy.
  5. Clarity & Red Flag Audit (10%) — buzzwords, first-person pronouns, formatting penalties.
"""

import re
import math
from functools import lru_cache
from typing import Dict, List, Optional, Any


# Standard ATS Section Headers
SECTION_PATTERNS = {
    "summary": re.compile(r"\b(summary|professional summary|about me|profile|objective)\b", re.I),
    "experience": re.compile(r"\b(experience|work experience|employment|work history|professional experience)\b", re.I),
    "education": re.compile(r"\b(education|academic background|academics|qualifications|degrees)\b", re.I),
    "skills": re.compile(r"\b(skills|technical skills|core competencies|technologies|proficiencies)\b", re.I),
    "projects": re.compile(r"\b(projects|personal projects|technical projects|selected projects)\b", re.I),
}

# Strong Executive Action Verbs
STRONG_ACTION_VERBS = {
    "accelerated", "achieved", "architected", "automated", "built", "centralized",
    "coached", "collaborated", "condensed", "consolidated", "converted", "created",
    "customized", "debugged", "decreased", "delivered", "deployed", "designed",
    "developed", "devised", "diminished", "directed", "doubled", "drafted",
    "drove", "eliminated", "engineered", "established", "evaluated", "exceeded",
    "executed", "expanded", "expedited", "fabricated", "facilitated", "formulated",
    "generated", "guided", "halved", "headed", "implemented", "improved",
    "increased", "initiated", "innovated", "inspected", "installed", "instituted",
    "integrated", "introduced", "invented", "launched", "led", "managed",
    "maximized", "mentored", "migrated", "minimized", "modeled", "modernized",
    "negotiated", "optimized", "orchestrated", "overhauled", "oversaw", "partnered",
    "pioneered", "planned", "produced", "programmed", "published", "rearchitected",
    "rebuilt", "reduced", "refactored", "resolved", "restructured", "revamped",
    "scaled", "scheduled", "secured", "simplified", "solved", "spearheaded",
    "standardized", "streamlined", "strengthened", "surpassed", "trained", "transformed",
    "tripled", "troubleshot", "unified", "upgraded", "validated", "yielded"
}

# Passive or Weak Duty Phrases (Penalized by ATS & Tech Recruiters)
WEAK_PHRASES = [
    r"\bresponsible for\b",
    r"\btasked with\b",
    r"\bworked on\b",
    r"\bhelped with\b",
    r"\bassisted in\b",
    r"\bduties included\b",
    r"\bhandled\b",
    r"\bparticipated in\b",
]

# Corporate Fluff & Overused Buzzwords (Penalized)
BUZZWORDS = [
    r"\bsynergy\b",
    r"\bgo-getter\b",
    r"\bhard worker\b",
    r"\bteam player\b",
    r"\bthink outside the box\b",
    r"\bresults-oriented\b",
    r"\bdetail-oriented\b",
    r"\bthought leader\b",
    r"\bself-starter\b",
    r"\bproactive individual\b",
    r"\bseasoned professional\b",
]

# Common Technical Keywords by Domain for Missing Keyword Suggestions
ROLE_KEYWORD_TAXONOMY = {
    "frontend": [
        "React", "TypeScript", "JavaScript", "Next.js", "Redux", "Tailwind CSS",
        "HTML5", "CSS3", "Webpack", "Vite", "REST APIs", "GraphQL", "Jest",
        "Performance Optimization", "Web Vitals", "Accessibility (a11y)", "Responsive Design"
    ],
    "backend": [
        "Node.js", "Python", "Go", "Java", "Express", "FastAPI", "Spring Boot",
        "PostgreSQL", "MongoDB", "Redis", "Docker", "Kubernetes", "Microservices",
        "REST APIs", "GraphQL", "gRPC", "AWS", "CI/CD", "Kafka", "SQL Optimization"
    ],
    "full stack": [
        "React", "Node.js", "TypeScript", "Next.js", "PostgreSQL", "MongoDB",
        "REST APIs", "GraphQL", "Docker", "AWS", "Git", "State Management",
        "CI/CD", "System Design", "Microservices", "Unit Testing"
    ],
    "data science": [
        "Python", "SQL", "Pandas", "NumPy", "Scikit-Learn", "PyTorch", "TensorFlow",
        "Machine Learning", "Data Visualization", "Jupyter", "A/B Testing",
        "Statistics", "Feature Engineering", "BigQuery", "ETL Pipelines"
    ],
    "devops": [
        "Docker", "Kubernetes", "AWS", "Terraform", "CI/CD", "GitHub Actions",
        "Linux", "Bash", "Prometheus", "Grafana", "Ansible", "Helm", "CloudFormation",
        "Site Reliability", "Networking", "Security"
    ],
    "mobile": [
        "React Native", "Flutter", "Swift", "Kotlin", "iOS", "Android",
        "Xcode", "Gradle", "App Store", "Play Store", "Firebase",
        "Push Notifications", "Responsive Design", "REST APIs"
    ],
    "machine learning": [
        "Python", "PyTorch", "TensorFlow", "Scikit-Learn", "NumPy", "Pandas",
        "Deep Learning", "Neural Networks", "NLP", "Computer Vision",
        "Feature Engineering", "Model Deployment", "MLOps", "Hugging Face"
    ],
    "security": [
        "Penetration Testing", "OWASP", "Security Auditing", "OAuth",
        "JWT", "SSL/TLS", "Encryption", "IAM", "SIEM", "SOC",
        "Vulnerability Assessment", "Network Security"
    ],
    "qa": [
        "Selenium", "Cypress", "Jest", "Playwright", "Postman",
        "Test Automation", "CI/CD", "Performance Testing", "API Testing",
        "Unit Testing", "Integration Testing", "BDD", "TDD"
    ],
    "product manager": [
        "Agile", "Scrum", "Jira", "Product Roadmap", "A/B Testing",
        "User Research", "KPIs", "OKRs", "Sprint Planning", "Stakeholder Management",
        "Competitive Analysis", "Go-to-Market"
    ],
}

# --- Phase 1 accuracy: aliases, heading-aware sections, anti-gaming helpers ---
SECTION_ALIASES = {
    "summary": ["summary", "professional summary", "about me", "profile", "objective", "career summary"],
    "experience": ["experience", "work experience", "employment", "work history", "professional experience", "employment history"],
    "education": ["education", "academic background", "academics", "qualifications", "degrees", "educational background"],
    "skills": ["skills", "technical skills", "core competencies", "technologies", "proficiencies", "technical proficiencies", "skill set"],
    "projects": ["projects", "personal projects", "technical projects", "selected projects", "key projects"],
}

KEYWORD_ALIASES = {
    "React": ["React", "ReactJS", "React.js", "React JS"],
    "JavaScript": ["JavaScript", "JS"],
    "TypeScript": ["TypeScript", "TS"],
    "Next.js": ["Next.js", "NextJS", "Next JS"],
    "Node.js": ["Node.js", "NodeJS", "Node JS", "Node"],
    "Express": ["Express", "ExpressJS", "Express.js"],
    "PostgreSQL": ["PostgreSQL", "Postgres"],
    "MongoDB": ["MongoDB", "Mongo DB", "Mongo"],
    "REST APIs": ["REST APIs", "REST API", "RESTful APIs", "RESTful API", "RESTful"],
    "GraphQL": ["GraphQL", "Graph QL"],
    "Tailwind CSS": ["Tailwind CSS", "TailwindCSS", "Tailwind"],
    "HTML5": ["HTML5", "HTML"],
    "CSS3": ["CSS3", "CSS"],
    "AWS": ["AWS", "Amazon Web Services"],
    "CI/CD": ["CI/CD", "CI CD", "CICD", "CI-CD", "continuous integration", "continuous delivery"],
    "Kubernetes": ["Kubernetes", "k8s"],
    "Machine Learning": ["Machine Learning", "machine-learning", "ML"],
    "Scikit-Learn": ["Scikit-Learn", "scikit learn", "sklearn"],
    "TensorFlow": ["TensorFlow", "TF"],
    "React Native": ["React Native", "RN"],
    "Accessibility (a11y)": ["Accessibility (a11y)", "Accessibility", "a11y"],
    "Microservices": ["Microservices", "micro-services", "micro services", "microservice"],
    "State Management": ["State Management", "state-management"],
    "System Design": ["System Design", "systems design"],
    "Unit Testing": ["Unit Testing", "unit tests", "unit test"],
    "Go": ["Go", "Golang"],
    "Spring Boot": ["Spring Boot", "SpringBoot"],
    "A/B Testing": ["A/B Testing", "AB testing", "A/B tests"],
    "SSL/TLS": ["SSL/TLS", "SSL", "TLS"],
    "Hugging Face": ["Hugging Face", "HuggingFace"],
    "Performance Optimization": ["Performance Optimization", "performance optimisation"],
    "Web Vitals": ["Web Vitals", "Core Web Vitals"],
    "SQL Optimization": ["SQL Optimization", "query optimization", "SQL optimisation"],
    "Model Deployment": ["Model Deployment", "model serving"],
    "Go-to-Market": ["Go-to-Market", "GTM"],
    "OKRs": ["OKRs", "OKR"],
    "KPIs": ["KPIs", "KPI"],
    "Python": ["Python"],
    "Java": ["Java"],
    "C++": ["C++"],
    "C#": ["C#", "C Sharp"],
    "C": ["C programming", "C language"],
    "R": ["R programming", "R language"],
    "PHP": ["PHP"],
    "Ruby": ["Ruby"],
    "Rust": ["Rust"],
    "Scala": ["Scala"],
    "Perl": ["Perl"],
    "MATLAB": ["MATLAB"],
    "SQL": ["SQL"],
    "NoSQL": ["NoSQL"],
    "Bash": ["Bash", "shell scripting"],
    "PowerShell": ["PowerShell"],
    "Objective-C": ["Objective-C", "ObjC"],
    "Dart": ["Dart"],
    "Angular": ["Angular", "AngularJS"],
    "Vue.js": ["Vue.js", "VueJS", "Vue"],
    "Svelte": ["Svelte"],
    "Redux": ["Redux"],
    "Zustand": ["Zustand"],
    "Webpack": ["Webpack"],
    "Vite": ["Vite"],
    "Babel": ["Babel"],
    "Sass": ["Sass", "SCSS"],
    "Less": ["Less CSS"],
    "Bootstrap": ["Bootstrap"],
    "Material UI": ["Material UI", "MUI"],
    "Chakra UI": ["Chakra UI", "Chakra"],
    "Responsive Design": ["Responsive Design", "responsive web design"],
    "SEO": ["SEO", "search engine optimization"],
    "PWA": ["PWA", "Progressive Web Apps", "Progressive Web App"],
    "Three.js": ["Three.js", "ThreeJS"],
    "D3.js": ["D3.js", "D3"],
    "jQuery": ["jQuery"],
    "Figma": ["Figma"],
    "Django": ["Django"],
    "Flask": ["Flask"],
    "FastAPI": ["FastAPI", "Fast API"],
    "Laravel": ["Laravel"],
    "Ruby on Rails": ["Ruby on Rails", "Rails"],
    "ASP.NET": ["ASP.NET"],
    ".NET": [".NET", "dotnet", "DotNet"],
    "NestJS": ["NestJS", "Nest.js"],
    "Koa": ["Koa", "Koa.js"],
    "gRPC": ["gRPC"],
    "WebSockets": ["WebSockets", "WebSocket", "Socket.io", "socketio"],
    "Kafka": ["Kafka", "Apache Kafka"],
    "RabbitMQ": ["RabbitMQ"],
    "Redis": ["Redis"],
    "Elasticsearch": ["Elasticsearch", "Elastic Search"],
    "OAuth": ["OAuth", "OAuth2", "OAuth 2.0"],
    "JWT": ["JWT", "JSON Web Tokens", "JSON Web Token"],
    "MySQL": ["MySQL"],
    "SQLite": ["SQLite"],
    "MariaDB": ["MariaDB"],
    "DynamoDB": ["DynamoDB"],
    "Cassandra": ["Cassandra", "Apache Cassandra"],
    "Firebase": ["Firebase"],
    "Supabase": ["Supabase"],
    "Prisma": ["Prisma"],
    "Snowflake": ["Snowflake"],
    "BigQuery": ["BigQuery", "Google BigQuery"],
    "Redshift": ["Redshift", "Amazon Redshift"],
    "ClickHouse": ["ClickHouse"],
    "Azure": ["Azure", "Microsoft Azure"],
    "GCP": ["GCP", "Google Cloud Platform", "Google Cloud"],
    "Terraform": ["Terraform"],
    "Ansible": ["Ansible"],
    "Jenkins": ["Jenkins"],
    "GitHub Actions": ["GitHub Actions"],
    "GitLab CI": ["GitLab CI", "GitLab CI/CD"],
    "CircleCI": ["CircleCI"],
    "Prometheus": ["Prometheus"],
    "Grafana": ["Grafana"],
    "Helm": ["Helm"],
    "ArgoCD": ["ArgoCD", "Argo CD"],
    "CloudFormation": ["CloudFormation", "AWS CloudFormation"],
    "AWS Lambda": ["AWS Lambda", "Lambda functions"],
    "EC2": ["EC2", "Amazon EC2"],
    "S3": ["Amazon S3", "S3 buckets"],
    "Linux": ["Linux"],
    "Nginx": ["Nginx"],
    "Docker": ["Docker"],
    "Site Reliability": ["Site Reliability", "SRE"],
    "Networking": ["Networking", "computer networking"],
    "Security": ["Security", "cybersecurity", "cyber security"],
    "Git": ["Git"],
    "GitHub": ["GitHub"],
    "GitLab": ["GitLab"],
    "Azure DevOps": ["Azure DevOps"],
    "Pandas": ["Pandas"],
    "NumPy": ["NumPy", "Numpy"],
    "PyTorch": ["PyTorch"],
    "Keras": ["Keras"],
    "Deep Learning": ["Deep Learning"],
    "Neural Networks": ["Neural Networks", "neural network"],
    "NLP": ["NLP", "Natural Language Processing"],
    "Computer Vision": ["Computer Vision"],
    "Feature Engineering": ["Feature Engineering"],
    "Data Visualization": ["Data Visualization", "data visualisation"],
    "Jupyter": ["Jupyter", "Jupyter Notebook"],
    "Statistics": ["Statistics", "statistical analysis"],
    "ETL Pipelines": ["ETL Pipelines", "ETL pipeline", "ETL"],
    "Apache Spark": ["Apache Spark", "Spark"],
    "Hadoop": ["Hadoop", "Apache Hadoop"],
    "Airflow": ["Airflow", "Apache Airflow"],
    "dbt": ["dbt"],
    "Databricks": ["Databricks"],
    "Tableau": ["Tableau"],
    "Power BI": ["Power BI", "PowerBI"],
    "Looker": ["Looker"],
    "Excel": ["Excel", "Microsoft Excel"],
    "MLOps": ["MLOps"],
    "MLflow": ["MLflow"],
    "LLMs": ["LLMs", "LLM", "Large Language Models", "Large Language Model"],
    "RAG": ["RAG", "Retrieval-Augmented Generation", "Retrieval Augmented Generation"],
    "LangChain": ["LangChain"],
    "OpenAI API": ["OpenAI API", "OpenAI"],
    "Prompt Engineering": ["Prompt Engineering"],
    "Vector Databases": ["Vector Databases", "vector database", "vector DB"],
    "Pinecone": ["Pinecone"],
    "FAISS": ["FAISS"],
    "BERT": ["BERT"],
    "Fine-Tuning": ["Fine-Tuning", "fine tuning", "finetuning"],
    "Generative AI": ["Generative AI", "GenAI", "Gen AI"],
    "Flutter": ["Flutter"],
    "Swift": ["Swift"],
    "Kotlin": ["Kotlin"],
    "iOS": ["iOS"],
    "Android": ["Android"],
    "Xcode": ["Xcode"],
    "SwiftUI": ["SwiftUI"],
    "Jetpack Compose": ["Jetpack Compose"],
    "Gradle": ["Gradle"],
    "Push Notifications": ["Push Notifications", "push notification"],
    "Jest": ["Jest"],
    "Cypress": ["Cypress"],
    "Playwright": ["Playwright"],
    "Selenium": ["Selenium"],
    "Pytest": ["Pytest", "pytest"],
    "JUnit": ["JUnit"],
    "Mocha": ["Mocha"],
    "Vitest": ["Vitest"],
    "Postman": ["Postman"],
    "Test Automation": ["Test Automation", "automated testing"],
    "API Testing": ["API Testing"],
    "Integration Testing": ["Integration Testing", "integration tests"],
    "Performance Testing": ["Performance Testing", "load testing"],
    "TDD": ["TDD", "test-driven development", "test driven development"],
    "BDD": ["BDD", "behavior-driven development", "behaviour-driven development"],
    "Penetration Testing": ["Penetration Testing", "pentesting", "pen testing"],
    "OWASP": ["OWASP"],
    "Vulnerability Assessment": ["Vulnerability Assessment"],
    "Network Security": ["Network Security"],
    "Encryption": ["Encryption"],
    "IAM": ["IAM", "identity and access management"],
    "SIEM": ["SIEM"],
    "Agile": ["Agile"],
    "Scrum": ["Scrum"],
    "Kanban": ["Kanban"],
    "Jira": ["Jira"],
    "Confluence": ["Confluence"],
    "Product Roadmap": ["Product Roadmap", "roadmapping"],
    "Stakeholder Management": ["Stakeholder Management"],
    "User Research": ["User Research"],
    "Competitive Analysis": ["Competitive Analysis"],
    "Sprint Planning": ["Sprint Planning"],
    "Data Analysis": ["Data Analysis", "data analytics"],
    "Data Structures": ["Data Structures"],
    "Algorithms": ["Algorithms"],
}
# Short/ambiguous aliases only count with exact casing (JS, TS, ML, TF, RN, Go).
CASE_SENSITIVE_ALIASES = {"JS", "TS", "ML", "TF", "RN", "Go", "LLM", "RAG"}

PHONE_PATTERNS = [
    re.compile(r"\+91[\s-]?[6-9]\d{4}[\s-]?\d{5}\b"),
    re.compile(r"\+1[\s.-]?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b"),
    re.compile(r"\+\d{1,3}[\s-]\d{4,5}[\s-]\d{4,6}\b"),
    re.compile(r"(?<![\d+])[6-9]\d{4}[\s-]\d{5}(?!\d)"),
    re.compile(r"(?<![\d+])[6-9]\d{9}(?!\d)"),
    re.compile(r"(?<![\d+])\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?!\d)"),
]

ACHIEVEMENT_CONTEXT = {
    "users", "clients", "customers", "latency", "revenue", "cost", "conversion",
    "coverage", "uptime", "defects", "sessions", "messages", "resumes", "schedule",
    "turnaround", "performance", "reliability", "delivery", "retention", "sales",
    "time", "hours", "requests", "accuracy", "errors", "failures", "growth",
}


@lru_cache(maxsize=None)
def _alias_regex(alias: str):
    body = re.escape(alias)
    body = body.replace(r"\ ", r"[\s-]+").replace(r"\-", r"[\s-]")
    flags = 0 if alias in CASE_SENSITIVE_ALIASES else re.I
    return re.compile(r"(?<![A-Za-z0-9+#.])" + body + r"(?![A-Za-z0-9+#])", flags)


def _keyword_line_matches(line: str, keyword: str):
    """Return non-overlapping match spans for a keyword or any of its aliases."""
    spans = []
    for alias in KEYWORD_ALIASES.get(keyword, [keyword]):
        for m in _alias_regex(alias).finditer(line):
            if not any(m.start() < e and s < m.end() for s, e in spans):
                spans.append((m.start(), m.end()))
    return spans


def _detect_section_heading(line: str):
    """A section counts only when a line is (mostly) the heading itself."""
    cleaned = line.strip().strip("#*_> ").strip()
    cleaned = re.sub(r"^[-\u2022*\u2013]\s*", "", cleaned)
    cleaned = re.sub(r"^\d+[.)]\s*", "", cleaned)
    if not cleaned or len(cleaned) > 48 or len(cleaned.split()) > 5:
        return None
    normalized = re.sub(r"[:\-\u2013]+$", "", cleaned).strip().lower()
    normalized = re.sub(r"\s+", " ", normalized)
    for section, aliases in SECTION_ALIASES.items():
        if normalized in aliases:
            return section
    return None


def _annotated_lines(text: str):
    """Yield (line, section) tracking the current heading-delimited section."""
    section = None
    for raw in (text or "").splitlines():
        heading = _detect_section_heading(raw)
        if heading:
            section = heading
            continue
        line = raw.strip().strip("\u2022-*\u2013 ").strip()
        if line:
            yield line, section


def _line_words(line: str):
    return re.findall(r"[A-Za-z][A-Za-z'-]*", line.lower())


def _verbs_in_line(line: str):
    return [w for w in _line_words(line) if w in STRONG_ACTION_VERBS]


def _is_list_only(line: str, section) -> bool:
    words = _line_words(line)
    verbs = _verbs_in_line(line)
    if section == "skills" and not (len(words) >= 10 and verbs):
        return True
    if line.count(",") >= 3 and not verbs:
        return True
    if len(verbs) >= 4 and len(words) < 20:
        return True
    tokens = line.split()
    if tokens:
        numeric_ratio = sum(1 for t in tokens if any(c.isdigit() for c in t)) / len(tokens)
        if numeric_ratio >= 0.35:
            return True
        tech_shaped = sum(
            1 for t in tokens
            if re.match(r"^[A-Z]", t.strip(",;|")) or any(c in t for c in "./+#")
        )
        if not verbs and len(tokens) >= 6 and tech_shaped / len(tokens) >= 0.55:
            return True
    if not verbs and len(re.findall(r"\d+(?:\.\d+)?%|\$\s?\d+|\b\d+\s?(?:users|ms|x)\b", line, re.I)) >= 3:
        return True
    return False


def _is_substantive(line: str, section) -> bool:
    return len(_line_words(line)) >= 6 and not _is_list_only(line, section)


# --- Phase 2: JD must-have vs preferred skill matching ---
# KEYWORD_ALIASES doubles as the known-skills dictionary (210 canonical skills:
# languages, frontend, backend, databases, cloud/DevOps, data/ML/AI, mobile,
# testing, tools/process). JD extraction uses the same alias matching as resumes.
JD_MUST_CUES = [
    r"must[-\s]?haves?", r"must have", r"you must",
    r"minimum qualifications", r"required qualifications",
    r"key requirements", r"core requirements", r"requirements?",
    r"required", r"essential", r"mandatory",
    r"strong experience (?:in|with)", r"proficiency in", r"proficient in",
]
JD_PREFERRED_CUES = [
    r"nice[-\s]?to[-\s]?haves?", r"good to have",
    r"preferred qualifications", r"preferred",
    r"bonus(?: points)?", r"a plus", r"plus(?=\s*:)",
    r"desirable", r"familiarity with",
]
_JD_CUE_REGEXES = (
    [(re.compile(r"\b" + p + r"\b", re.I), "must") for p in JD_MUST_CUES]
    + [(re.compile(r"\b" + p + r"\b", re.I), "preferred") for p in JD_PREFERRED_CUES]
)
# Headings that end a must/preferred section without classifying what follows.
_JD_GENERIC_HEADINGS = (
    "about", "responsibilities", "what you", "what we", "benefits", "perks",
    "compensation", "how to apply", "equal opportunity", "overview", "the role",
    "job description", "who we are", "location", "salary", "interview process",
    "our team", "company overview", "day to day", "your role", "the opportunity",
)


def _jd_cue_matches(line: str):
    """Non-overlapping (start, end, class) cue matches, longest wins on overlap."""
    found = []
    for regex, cls in _JD_CUE_REGEXES:
        for m in regex.finditer(line):
            found.append((m.start(), m.end(), cls))
    found.sort(key=lambda c: (-(c[1] - c[0]), c[0]))
    accepted = []
    for cue in found:
        if not any(cue[0] < e and s < cue[1] for s, e, _ in accepted):
            accepted.append(cue)
    return sorted(accepted)


def _extract_skills(segment: str):
    """Known skills in a text segment: [(skill, mention_count)] in first-mention
    order. Overlapping matches across skills resolve to the longest span, so
    'React Native' yields React Native (not React) and 'GitHub Actions'
    yields GitHub Actions (not GitHub)."""
    spans = []
    for skill in KEYWORD_ALIASES:
        for start, end in _keyword_line_matches(segment, skill):
            spans.append((start, end, skill))
    spans.sort(key=lambda sp: (-(sp[1] - sp[0]), sp[0]))
    accepted = []
    for span in spans:
        if not any(span[0] < e and s < span[1] for s, e, _ in accepted):
            accepted.append(span)
    accepted.sort()
    counts = {}
    order = []
    for _, _, skill in accepted:
        if skill not in counts:
            counts[skill] = 0
            order.append(skill)
        counts[skill] += 1
    return [(skill, counts[skill]) for skill in order]


def extract_jd_skills(job_description: str) -> Dict[str, Any]:
    """Classify JD skills as must-have vs preferred.

    Rules: skills in a must/preferred section or cue line take that class
    (must-have wins if a skill appears in both). Inline labels work
    ('Required: React', 'Nice to have: GraphQL', 'GraphQL is a plus').
    Unclassified mentions are ignored when the JD has explicit cues; if the
    JD has no cues at all, every extracted skill is must-have, weighted by
    mention frequency: weight = 1 + 0.5 * (min(mentions, 4) - 1).
    """
    mentions: Dict[str, int] = {}
    mention_order: List[str] = []
    classified: Dict[str, str] = {}
    must_order: List[str] = []
    preferred_order: List[str] = []
    has_cues = False
    section = None

    def classify(skill: str, cls: str):
        if classified.get(skill) == "must":
            return
        if cls == "must":
            classified[skill] = "must"
            must_order.append(skill)
            if skill in preferred_order:
                preferred_order.remove(skill)
        elif skill not in classified:
            classified[skill] = "preferred"
            preferred_order.append(skill)

    for raw in (job_description or "").splitlines():
        line = raw.strip().strip("#*_> ").strip()
        line = re.sub(r"^[-\u2022*\u2013]\s*", "", line).strip()
        if not line:
            continue
        for skill, count in _extract_skills(line):
            if skill not in mentions:
                mentions[skill] = 0
                mention_order.append(skill)
            mentions[skill] += count

        cues = _jd_cue_matches(line)
        if not cues:
            normalized = re.sub(r"[:\-\u2013]+$", "", line).strip().lower()
            if len(line.split()) <= 6 and any(
                normalized == h or normalized.startswith(h + " ") for h in _JD_GENERIC_HEADINGS
            ):
                section = None
                continue
            if line.endswith(":") and len(line.split()) <= 4 and not _extract_skills(line):
                section = None
                continue
            if section:
                for skill, _ in _extract_skills(line):
                    classify(skill, section)
            continue

        has_cues = True
        # Classify clause by clause (split on sentence boundaries), segmenting
        # each clause at cue boundaries: text before the first cue is
        # unclassified; each cue owns the text after it up to the next cue.
        line_classified = []
        for clause in re.split(r"(?<=[.;])\s+", line):
            clause_cues = _jd_cue_matches(clause)
            if not clause_cues:
                continue
            segments = [(None, clause[: clause_cues[0][0]])]
            for i, (start, end, cls) in enumerate(clause_cues):
                seg_end = clause_cues[i + 1][0] if i + 1 < len(clause_cues) else len(clause)
                segments.append((cls, clause[end:seg_end]))
            seg_skills = [_extract_skills(seg) for _, seg in segments]
            for i, (cls, _) in enumerate(segments):
                if cls is None:
                    continue
                skills = [s for s, _ in seg_skills[i]]
                if not skills and i > 0 and segments[i - 1][0] is None:
                    # Trailing cue: 'React experience is required', 'GraphQL is a plus'.
                    skills = [s for s, _ in seg_skills[i - 1]]
                for skill in skills:
                    classify(skill, cls)
                    line_classified.append(skill)
        # A cue line naming no skills is a section heading ('Requirements:').
        if not line_classified and len(line.split()) <= 8:
            section = cues[-1][2]

    if classified:
        return {
            "mustHave": must_order,
            "preferred": preferred_order,
            "weights": {s: 1.0 for s in must_order + preferred_order},
            "mentions": mentions,
            "classificationSource": "explicit-cues",
        }
    if mentions:
        return {
            "mustHave": mention_order,
            "preferred": [],
            "weights": {
                s: 1.0 + 0.5 * (min(mentions[s], 4) - 1) for s in mention_order
            },
            "mentions": mentions,
            "classificationSource": "mention-frequency",
        }
    return {
        "mustHave": [],
        "preferred": [],
        "weights": {},
        "mentions": {},
        "classificationSource": "none",
    }


def _skill_resume_credit(lines, skill: str):
    """Phase 1 context credit for one skill: demonstrated in experience/projects
    (1.0) > substantive mention (0.8) > short mention (0.6) > list-only (0.4)."""
    best = 0.0
    occurrences = 0
    for line, section in lines:
        spans = _keyword_line_matches(line, skill)
        if not spans:
            continue
        occurrences += len(spans)
        if _is_substantive(line, section) and (section in ("experience", "projects") or _verbs_in_line(line)):
            credit = 1.0
        elif _is_substantive(line, section):
            credit = 0.8
        elif _is_list_only(line, section):
            credit = 0.4
        else:
            credit = 0.6
        best = max(best, credit)
    return best, occurrences


def _must_have_cap(must_coverage: float) -> float:
    """Relevance cap from must-have coverage (0-1), smooth piecewise curve:
    below 50% coverage relevance is capped at 45 no matter how strong the
    rest of the resume is; from 50% the cap rises linearly (75% -> 70,
    90% -> 85); 100 is reachable only with full must-have coverage, so
    missing even one must-have prevents a perfect relevance score."""
    if must_coverage >= 1.0:
        return 100.0
    if must_coverage < 0.5:
        return 45.0
    return 45.0 + (must_coverage - 0.5) * 100.0


class AtsScoringEngine:
    """Enterprise-grade ATS resume parsing and rating engine."""

    def __init__(self):
        self.email_regex = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
        self.linkedin_regex = re.compile(r"linkedin\.com/in/[a-zA-Z0-9_-]+", re.I)
        self.github_regex = re.compile(r"github\.com/[a-zA-Z0-9_-]+", re.I)

        # Metrics patterns: percentages, currency, multipliers, scale metrics
        self.metric_regex = re.compile(
            r"(\b\d+(\.\d+)?%|\$\s?\d+([,\.]\d+)?\s?[kKmMbB]?|\b\d+\s?(k|K|M|B|x|X)\b|\b\d{2,}\+?\s?(users|clients|requests|ms|qps|rps|seconds|hours|minutes|teams|engineers|stores|endpoints|stars|resumes|messages|sessions|features)\b)",
            re.I
        )

    def evaluate(
        self,
        resume_text: str,
        target_role: Optional[str] = None,
        job_description: Optional[str] = None,
        sentence_bert_model: Optional[Any] = None
    ) -> Dict[str, Any]:
        """
        Runs comprehensive 5-dimensional ATS rating.
        Returns overall score (0-100), letter grade, dimension breakdowns,
        detected metrics, critical blocker fixes, and positive signals.
        """
        text = resume_text or ""
        clean_text = " ".join(text.split())
        words = clean_text.split()
        word_count = len(words)

        # 1. Parseability & Structure (Weight: 20%)
        parse_res = self._eval_parseability(text, word_count)

        # 2. Quantifiable Impact & Metrics (Weight: 25%)
        impact_res = self._eval_impact(text)

        # 3. Action Verb Strength (Weight: 20%)
        action_res = self._eval_action_verbs(text)

        # 4. Role & Keyword Relevance (Weight: 25%)
        relevance_res = self._eval_relevance(text, target_role, job_description, sentence_bert_model)

        # 5. Clarity & Red Flags (Weight: 10%)
        clarity_res = self._eval_clarity_and_red_flags(text, word_count)

        # Compute Weighted Score
        weighted_score = (
            (parse_res["score"] * 0.20) +
            (impact_res["score"] * 0.25) +
            (action_res["score"] * 0.20) +
            (relevance_res["score"] * 0.25) +
            (clarity_res["score"] * 0.10)
        )
        overall_score = max(0, min(100, round(weighted_score)))

        # Assign Letter Grade & Status
        if overall_score >= 90:
            grade = "A+"
            status = "ATS Leader — High Interview Probability"
        elif overall_score >= 80:
            grade = "A"
            status = "Strong Match — Passes Most Filters"
        elif overall_score >= 70:
            grade = "B"
            status = "Competitive — Minor Optimizations Needed"
        elif overall_score >= 55:
            grade = "C"
            status = "Borderline — High Risk of Automated Filtering"
        else:
            grade = "Needs Work"
            status = "At Risk — Substantial ATS Gaps Detected"

        # Compile Critical Issues and Positive Signals
        critical_fixes = []
        positive_signals = []

        jd_match = relevance_res.get("jd_match") or {}
        if jd_match.get("missingMustHave"):
            critical_fixes.append(
                "Missing must-have skill(s) for this job: "
                + ", ".join(jd_match["missingMustHave"])
                + ". Add evidence of these in experience/projects, or expect automated filtering."
            )
        if not parse_res["has_email"]:
            critical_fixes.append("Missing or unparseable email address in contact header.")
        if not parse_res["has_phone"]:
            critical_fixes.append("Missing phone number for recruiter outreach.")
        if parse_res["sections_found_count"] < 3:
            critical_fixes.append(f"Only {parse_res['sections_found_count']}/5 standard section headers detected. Use standard titles (Experience, Education, Skills, Projects).")
        if impact_res["credited_metrics"] < 3:
            critical_fixes.append(f"Only {impact_res['metrics_count']} quantified metrics found. Modern ATS algorithms heavily prioritize numbers, %, and quantifiable outcomes.")
        if action_res["weak_phrases_count"] > 1:
            critical_fixes.append(f"Found {action_res['weak_phrases_count']} passive phrases (e.g. 'responsible for'). Replace with assertive executive verbs (e.g. 'Engineered', 'Spearheaded').")
        if clarity_res["first_person_count"] > 2:
            critical_fixes.append(f"Found {clarity_res['first_person_count']} first-person pronouns ('I', 'me', 'my'). Technical resumes should use concise 3rd-person phrasing.")
        if word_count < 250:
            critical_fixes.append(f"Resume is very brief ({word_count} words). Aim for 400-900 words to provide adequate keyword density.")

        if parse_res["has_linkedin"]:
            positive_signals.append("LinkedIn profile link properly detected.")
        if parse_res["has_github"]:
            positive_signals.append("GitHub / portfolio link detected.")
        if impact_res["credited_metrics"] >= 5:
            positive_signals.append(f"Excellent quantifiable impact: {impact_res['metrics_count']} data metrics detected.")
        if action_res["credited_verbs"] >= 8:
            positive_signals.append(f"High-impact vocabulary: {action_res['strong_verbs_count']} strong action verbs used.")
        if jd_match.get("mustHave") and not jd_match.get("missingMustHave"):
            positive_signals.append("All must-have skills for this job are evidenced in the resume.")
        if relevance_res["matched_keywords_count"] >= 6:
            positive_signals.append(f"Strong keyword alignment: {relevance_res['matched_keywords_count']} core domain competencies matched.")

        return {
            "overallScore": overall_score,
            "grade": grade,
            "status": status,
            "wordCount": word_count,
            "dimensions": {
                "parseability": {
                    "score": parse_res["score"],
                    "weight": "20%",
                    "label": "Formatting & Parseability",
                    "details": parse_res,
                },
                "quantifiedImpact": {
                    "score": impact_res["score"],
                    "weight": "25%",
                    "label": "Google X-Y-Z Quantified Impact",
                    "details": impact_res,
                },
                "actionVerbs": {
                    "score": action_res["score"],
                    "weight": "20%",
                    "label": "Action Verb Strength",
                    "details": action_res,
                },
                "roleRelevance": {
                    "score": relevance_res["score"],
                    "weight": "25%",
                    "label": "Skill & Keyword Relevance",
                    "details": relevance_res,
                },
                "clarityAudit": {
                    "score": clarity_res["score"],
                    "weight": "10%",
                    "label": "Clarity & Red Flag Audit",
                    "details": clarity_res,
                },
            },
            "criticalFixes": critical_fixes[:5],
            "positiveSignals": positive_signals[:5],
            "metricsDetected": impact_res["samples"][:8],
            "actionVerbsUsed": action_res["found_verbs"][:10],
            "missingKeywords": relevance_res.get("missing_keywords", [])[:8],
            "matchedKeywords": relevance_res.get("matched_keywords", [])[:12],
            "jdMatch": jd_match,
            "antiGaming": {
                "listOnlyKeywordRatio": relevance_res.get("list_only_keyword_ratio", 0),
                "bareListMetrics": impact_res.get("bare_list_metrics", 0),
                "creditedMetrics": impact_res.get("credited_metrics", 0),
                "creditedVerbs": action_res.get("credited_verbs", 0),
            },
            "engine": "SkillForge ATS Model v2.2 (Sentence-BERT + JD Must-Have Matching)",
        }

    def _eval_parseability(self, text: str, word_count: int) -> Dict[str, Any]:
        has_email = bool(self.email_regex.search(text))
        has_phone = any(p.search(text) for p in PHONE_PATTERNS)
        has_linkedin = bool(self.linkedin_regex.search(text))
        has_github = bool(self.github_regex.search(text))
        sections_found = {name: False for name in SECTION_ALIASES}
        for raw in (text or "").splitlines():
            heading = _detect_section_heading(raw)
            if heading:
                sections_found[heading] = True
        sec_count = sum(1 for v in sections_found.values() if v)
        score = 0
        if has_email: score += 20
        if has_phone: score += 15
        if has_linkedin or has_github: score += 15
        score += sec_count * 8
        if 400 <= word_count <= 1100:
            score += 10
        elif 250 <= word_count <= 1400:
            score += 5
        return {
            "score": min(100, score),
            "has_email": has_email,
            "has_phone": has_phone,
            "has_linkedin": has_linkedin,
            "has_github": has_github,
            "sections_found": sections_found,
            "sections_found_count": sec_count,
        }

    def _eval_impact(self, text: str) -> Dict[str, Any]:
        samples = []
        seen = set()
        effective = 0.0
        bare_list_metrics = 0
        seen_lines = set()
        for line, section in _annotated_lines(text):
            norm_line = " ".join(_line_words(line))
            is_duplicate_line = norm_line in seen_lines
            seen_lines.add(norm_line)
            found = []
            for m in self.metric_regex.finditer(line):
                val = m.group(0).strip()
                if val.lower() not in [f.lower() for f in found]:
                    found.append(val)
            if not found:
                continue
            words = _line_words(line)
            verbs = _verbs_in_line(line)
            substantive = _is_substantive(line, section)
            has_context = bool(set(words) & ACHIEVEMENT_CONTEXT)
            if substantive and verbs:
                factor = 1.0
            elif substantive and has_context:
                factor = 0.7
            elif substantive:
                factor = 0.4
            else:
                factor = 0.12
                bare_list_metrics += len(found)
            for i, val in enumerate(found):
                credit = factor if i < 2 else 0.05
                if is_duplicate_line:
                    credit *= 0.05
                elif val.lower() in seen:
                    credit *= 0.25
                else:
                    seen.add(val.lower())
                    samples.append(val)
                effective += credit
        effective = min(effective, 10.0)
        score = round(100 * (1 - math.exp(-0.45 * effective))) if effective > 0 else 0
        return {
            "score": score,
            "metrics_count": len(samples),
            "credited_metrics": round(effective, 2),
            "bare_list_metrics": bare_list_metrics,
            "samples": samples,
            "feedback": (
                "Excellent quantifiable metrics detected." if score >= 85
                else "Add numbers, percentages (%), and outcomes inside achievement bullets (verb + what you did + metric)."
            ),
        }

    def _eval_action_verbs(self, text: str) -> Dict[str, Any]:
        found_strong = set()
        effective = 0.0
        list_credit = 0.0
        credited = set()
        for line, section in _annotated_lines(text):
            line_verbs = []
            for v in _verbs_in_line(line):
                if v not in line_verbs:
                    line_verbs.append(v)
            found_strong.update(line_verbs)
            if _is_substantive(line, section):
                for i, v in enumerate(line_verbs):
                    if v in credited:
                        continue
                    credited.add(v)
                    effective += 1.0 if i < 2 else 0.1
            else:
                for v in line_verbs:
                    if v not in credited and list_credit < 0.8:
                        credited.add(v)
                        list_credit += 0.12
        effective = min(effective + list_credit, 10.0)
        weak_found = []
        for wp in WEAK_PHRASES:
            weak_found.extend([f.lower() for f in re.findall(wp, text, re.I)])
        base = round(100 * (1 - math.exp(-0.32 * effective))) if effective > 0 else 0
        score = max(0, min(100, base - len(weak_found) * 8))
        return {
            "score": score,
            "strong_verbs_count": len(found_strong),
            "credited_verbs": round(effective, 2),
            "weak_phrases_count": len(weak_found),
            "found_verbs": sorted(found_strong),
            "weak_phrases_found": list(set(weak_found)),
        }

    def _eval_relevance(
        self,
        text: str,
        target_role: Optional[str],
        job_description: Optional[str],
        sentence_bert_model: Optional[Any]
    ) -> Dict[str, Any]:
        role_key = "full stack"
        if target_role:
            r = target_role.lower()
            if "front" in r: role_key = "frontend"
            elif "back" in r: role_key = "backend"
            elif "mobile" in r or "ios" in r or "android" in r or "flutter" in r: role_key = "mobile"
            elif "security" in r or "cyber" in r or "pentest" in r or "infosec" in r: role_key = "security"
            elif "qa" in r or "test" in r or "quality" in r or "sdet" in r: role_key = "qa"
            elif ("product" in r and "manager" in r) or "product owner" in r: role_key = "product manager"
            elif "devops" in r or "cloud" in r or "sre" in r or "platform" in r: role_key = "devops"
            elif "machine" in r or "artificial" in r or re.search(r"\bml\b", r) or r.strip().startswith("ai "): role_key = "machine learning"
            elif "data" in r: role_key = "data science"

        lines = list(_annotated_lines(text))
        jd = extract_jd_skills(job_description) if job_description else None
        jd_mode = bool(jd and (jd["mustHave"] or jd["preferred"]))

        matched, missing = [], []
        credit_total = 0.0
        list_only_matched = 0
        excess_occurrences = 0
        jd_match = {
            "mustHave": [], "preferred": [],
            "matchedMustHave": [], "missingMustHave": [],
            "matchedPreferred": [], "missingPreferred": [],
            "mustHaveCoverage": None, "preferredCoverage": None,
            "perSkillCredit": {}, "classificationSource": "none",
        }
        must_cap = None

        if jd_mode:
            # Phase 2: JD coverage drives relevance. Must-have coverage is
            # weighted 70%, preferred 30% (renormalized if only one class is
            # present), so missing preferred skills only cost their share
            # while missing must-haves also trigger the _must_have_cap curve.
            credits = {}
            for skill in jd["mustHave"] + jd["preferred"]:
                best, occurrences = _skill_resume_credit(lines, skill)
                credits[skill] = best
                excess_occurrences += max(0, occurrences - 2)
                credit_total += best
                if best > 0:
                    matched.append(skill)
                    if best <= 0.4:
                        list_only_matched += 1
                else:
                    missing.append(skill)

            def coverage(skills):
                if not skills:
                    return None
                total_weight = sum(jd["weights"][s] for s in skills)
                earned = sum(jd["weights"][s] * credits[s] for s in skills)
                return earned / total_weight if total_weight else 0.0

            must_cov = coverage(jd["mustHave"])
            pref_cov = coverage(jd["preferred"])
            if must_cov is not None and pref_cov is not None:
                raw = 100 * (0.7 * must_cov + 0.3 * pref_cov)
            elif must_cov is not None:
                raw = 100 * must_cov
            else:
                raw = 100 * pref_cov
            base_score = round(raw)
            if must_cov is not None:
                must_cap = _must_have_cap(must_cov)
                base_score = min(base_score, round(must_cap))
            jd_match = {
                "mustHave": jd["mustHave"],
                "preferred": jd["preferred"],
                "matchedMustHave": [s for s in jd["mustHave"] if credits[s] > 0],
                "missingMustHave": [s for s in jd["mustHave"] if credits[s] == 0],
                "matchedPreferred": [s for s in jd["preferred"] if credits[s] > 0],
                "missingPreferred": [s for s in jd["preferred"] if credits[s] == 0],
                "mustHaveCoverage": round(must_cov * 100, 1) if must_cov is not None else None,
                "preferredCoverage": round(pref_cov * 100, 1) if pref_cov is not None else None,
                "perSkillCredit": {s: credits[s] for s in jd["mustHave"] + jd["preferred"]},
                "classificationSource": jd["classificationSource"],
            }
        else:
            # No JD (or no extractable JD skills): Phase 1 taxonomy behavior.
            expected_keywords = ROLE_KEYWORD_TAXONOMY.get(role_key, ROLE_KEYWORD_TAXONOMY["full stack"])
            for kw in expected_keywords:
                best, occurrences = _skill_resume_credit(lines, kw)
                excess_occurrences += max(0, occurrences - 2)
                if best > 0:
                    matched.append(kw)
                    credit_total += best
                    if best <= 0.4:
                        list_only_matched += 1
                else:
                    missing.append(kw)
            base_score = round(100 * credit_total / max(1, len(expected_keywords)))

        list_only_ratio = (list_only_matched / len(matched)) if matched else 0.0
        if list_only_ratio >= 0.7:
            base_score = min(base_score, 45)
        base_score = max(0, base_score - min(20, round(excess_occurrences * 1.5)))

        semantic_sim = None
        if sentence_bert_model and (job_description or target_role):
            try:
                reference_text = job_description if job_description else f"Job description and requirements for a {target_role} role."
                from sentence_transformers import util
                embeddings = sentence_bert_model.encode([text[:6000], reference_text[:6000]], convert_to_tensor=True, show_progress_bar=False)
                sim = float(util.cos_sim(embeddings[0], embeddings[1])[0][0])
                semantic_sim = round(max(0.0, min(1.0, sim)), 3)
                # Calibrate raw cosine (typically 0.15-0.7) onto a 0-100 scale.
                calibrated = max(0.0, min(1.0, (semantic_sim - 0.15) / 0.55)) * 100
                if jd_mode:
                    # JD keyword coverage dominates; semantic similarity is a
                    # minority signal and caps are re-applied after blending so
                    # it can never override missing must-haves.
                    base_score = round(base_score * 0.75 + calibrated * 0.25)
                elif job_description:
                    base_score = round(base_score * 0.5 + calibrated * 0.5)
                else:
                    base_score = round(base_score * 0.7 + calibrated * 0.3)
                if must_cap is not None:
                    base_score = min(base_score, round(must_cap))
                if list_only_ratio >= 0.7:
                    base_score = min(base_score, 45)
            except Exception:
                pass

        return {
            "score": min(100, max(0, base_score)),
            "target_role": target_role or "Full Stack Developer",
            "matched_keywords": matched,
            "matched_keywords_count": len(matched),
            "missing_keywords": missing,
            "semantic_similarity": semantic_sim,
            "list_only_keyword_ratio": round(list_only_ratio, 2),
            "keyword_credit": round(credit_total, 2),
            "jd_match": jd_match,
        }

    def _eval_clarity_and_red_flags(self, text: str, word_count: int) -> Dict[str, Any]:
        first_person_count = len(re.findall(r"\b(i|me|my|mine|myself)\b", text, re.I))
        buzzwords_found = []
        for bw in BUZZWORDS:
            buzzwords_found.extend([m.lower() for m in re.findall(bw, text, re.I)])
        if word_count == 0:
            base = 0
        elif word_count < 30:
            base = 15
        elif word_count < 80:
            base = 35
        elif word_count < 150:
            base = 55
        elif word_count < 250:
            base = 75
        elif word_count > 1600:
            base = 85
        else:
            base = 100
        score = base
        score -= min(35, first_person_count * 7)
        score -= min(35, len(buzzwords_found) * 10)
        # Repetition / filler penalty.
        words = _line_words(text)
        if word_count >= 200 and words:
            unique_ratio = len(set(words)) / len(words)
            if unique_ratio < 0.35:
                score -= min(25, round((0.35 - unique_ratio) * 100))
        norm_lines = [" ".join(_line_words(l)) for l, _ in _annotated_lines(text)]
        norm_lines = [l for l in norm_lines if len(l.split()) > 3]
        if norm_lines:
            duplicate_fraction = 1 - len(set(norm_lines)) / len(norm_lines)
            score -= min(30, round(duplicate_fraction * 60))
        return {
            "score": max(0, min(100, score)),
            "first_person_count": first_person_count,
            "buzzwords_found": list(set(buzzwords_found)),
            "buzzwords_count": len(buzzwords_found),
        }


# Global singleton
ats_engine = AtsScoringEngine()
