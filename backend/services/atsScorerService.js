/**
 * ATS Scorer Service (Node.js layer)
 * ----------------------------------
 * Direct bridge to the dedicated ATS Scoring Engine in ml-service/ (Sentence-BERT + Structural Heuristics).
 * Includes an internal, zero-dependency Node.js fallback scorer so the ATS checker works even if ml-service is offline.
 *
 * Phase 1+2 accuracy: the fallback mirrors ml-service/ats_scorer.py — JD
 * must-have vs preferred matching, alias/synonym
 * keyword matching, heading-aware section detection, Indian/international phone
 * formats, anti-gaming context checks (metrics/verbs/keywords need achievement
 * context, not bare lists), and no score floors. Keep the two in parity; the
 * golden tests in backend/tests/ and ml-service/tests/ enforce it.
 */
const mlServiceClient = require('./mlServiceClient');

const STRONG_VERBS = new Set([
  'accelerated', 'achieved', 'architected', 'automated', 'built', 'centralized',
  'coached', 'collaborated', 'condensed', 'consolidated', 'converted', 'created',
  'customized', 'debugged', 'decreased', 'delivered', 'deployed', 'designed',
  'developed', 'devised', 'diminished', 'directed', 'doubled', 'drafted',
  'drove', 'eliminated', 'engineered', 'established', 'evaluated', 'exceeded',
  'executed', 'expanded', 'expedited', 'fabricated', 'facilitated', 'formulated',
  'generated', 'guided', 'halved', 'headed', 'implemented', 'improved',
  'increased', 'initiated', 'innovated', 'inspected', 'installed', 'instituted',
  'integrated', 'introduced', 'invented', 'launched', 'led', 'managed',
  'maximized', 'mentored', 'migrated', 'minimized', 'modeled', 'modernized',
  'negotiated', 'optimized', 'orchestrated', 'overhauled', 'oversaw', 'partnered',
  'pioneered', 'planned', 'produced', 'programmed', 'published', 'rearchitected',
  'rebuilt', 'reduced', 'refactored', 'resolved', 'restructured', 'revamped',
  'scaled', 'scheduled', 'secured', 'simplified', 'solved', 'spearheaded',
  'standardized', 'streamlined', 'strengthened', 'surpassed', 'trained', 'transformed',
  'tripled', 'troubleshot', 'unified', 'upgraded', 'validated', 'yielded',
]);

const WEAK_PHRASES = [
  /\bresponsible for\b/gi, /\btasked with\b/gi, /\bworked on\b/gi,
  /\bhelped with\b/gi, /\bassisted in\b/gi, /\bduties included\b/gi,
  /\bhandled\b/gi, /\bparticipated in\b/gi,
];

const BUZZWORDS = [
  /\bsynergy\b/gi, /\bgo-getter\b/gi, /\bhard worker\b/gi, /\bteam player\b/gi,
  /\bthink outside the box\b/gi, /\bresults-oriented\b/gi, /\bdetail-oriented\b/gi,
  /\bthought leader\b/gi, /\bself-starter\b/gi, /\bproactive individual\b/gi,
  /\bseasoned professional\b/gi,
];

// Aligned with ROLE_KEYWORD_TAXONOMY in ml-service/ats_scorer.py.
const ROLE_KEYWORDS = {
  frontend: ['React', 'TypeScript', 'JavaScript', 'Next.js', 'Redux', 'Tailwind CSS', 'HTML5', 'CSS3', 'Webpack', 'Vite', 'REST APIs', 'GraphQL', 'Jest', 'Performance Optimization', 'Web Vitals', 'Accessibility (a11y)', 'Responsive Design'],
  backend: ['Node.js', 'Python', 'Go', 'Java', 'Express', 'FastAPI', 'Spring Boot', 'PostgreSQL', 'MongoDB', 'Redis', 'Docker', 'Kubernetes', 'Microservices', 'REST APIs', 'GraphQL', 'gRPC', 'AWS', 'CI/CD', 'Kafka', 'SQL Optimization'],
  'full stack': ['React', 'Node.js', 'TypeScript', 'Next.js', 'PostgreSQL', 'MongoDB', 'REST APIs', 'GraphQL', 'Docker', 'AWS', 'Git', 'State Management', 'CI/CD', 'System Design', 'Microservices', 'Unit Testing'],
  'data science': ['Python', 'SQL', 'Pandas', 'NumPy', 'Scikit-Learn', 'PyTorch', 'TensorFlow', 'Machine Learning', 'Data Visualization', 'Jupyter', 'A/B Testing', 'Statistics', 'Feature Engineering', 'BigQuery', 'ETL Pipelines'],
  devops: ['Docker', 'Kubernetes', 'AWS', 'Terraform', 'CI/CD', 'GitHub Actions', 'Linux', 'Bash', 'Prometheus', 'Grafana', 'Ansible', 'Helm', 'CloudFormation', 'Site Reliability', 'Networking', 'Security'],
  mobile: ['React Native', 'Flutter', 'Swift', 'Kotlin', 'iOS', 'Android', 'Xcode', 'Gradle', 'App Store', 'Play Store', 'Firebase', 'Push Notifications', 'Responsive Design', 'REST APIs'],
  'machine learning': ['Python', 'PyTorch', 'TensorFlow', 'Scikit-Learn', 'NumPy', 'Pandas', 'Deep Learning', 'Neural Networks', 'NLP', 'Computer Vision', 'Feature Engineering', 'Model Deployment', 'MLOps', 'Hugging Face'],
  security: ['Penetration Testing', 'OWASP', 'Security Auditing', 'OAuth', 'JWT', 'SSL/TLS', 'Encryption', 'IAM', 'SIEM', 'SOC', 'Vulnerability Assessment', 'Network Security'],
  qa: ['Selenium', 'Cypress', 'Jest', 'Playwright', 'Postman', 'Test Automation', 'CI/CD', 'Performance Testing', 'API Testing', 'Unit Testing', 'Integration Testing', 'BDD', 'TDD'],
  'product manager': ['Agile', 'Scrum', 'Jira', 'Product Roadmap', 'A/B Testing', 'User Research', 'KPIs', 'OKRs', 'Sprint Planning', 'Stakeholder Management', 'Competitive Analysis', 'Go-to-Market'],
};

const SECTION_ALIASES = {
  summary: ['summary', 'professional summary', 'about me', 'profile', 'objective', 'career summary'],
  experience: ['experience', 'work experience', 'employment', 'work history', 'professional experience', 'employment history'],
  education: ['education', 'academic background', 'academics', 'qualifications', 'degrees', 'educational background'],
  skills: ['skills', 'technical skills', 'core competencies', 'technologies', 'proficiencies', 'technical proficiencies', 'skill set'],
  projects: ['projects', 'personal projects', 'technical projects', 'selected projects', 'key projects'],
};

const KEYWORD_ALIASES = {
  React: ['React', 'ReactJS', 'React.js', 'React JS'],
  JavaScript: ['JavaScript', 'JS'],
  TypeScript: ['TypeScript', 'TS'],
  'Next.js': ['Next.js', 'NextJS', 'Next JS'],
  'Node.js': ['Node.js', 'NodeJS', 'Node JS', 'Node'],
  Express: ['Express', 'ExpressJS', 'Express.js'],
  PostgreSQL: ['PostgreSQL', 'Postgres'],
  MongoDB: ['MongoDB', 'Mongo DB', 'Mongo'],
  'REST APIs': ['REST APIs', 'REST API', 'RESTful APIs', 'RESTful API', 'RESTful'],
  GraphQL: ['GraphQL', 'Graph QL'],
  'Tailwind CSS': ['Tailwind CSS', 'TailwindCSS', 'Tailwind'],
  HTML5: ['HTML5', 'HTML'],
  CSS3: ['CSS3', 'CSS'],
  AWS: ['AWS', 'Amazon Web Services'],
  'CI/CD': ['CI/CD', 'CI CD', 'CICD', 'CI-CD', 'continuous integration', 'continuous delivery'],
  Kubernetes: ['Kubernetes', 'k8s'],
  'Machine Learning': ['Machine Learning', 'machine-learning', 'ML'],
  'Scikit-Learn': ['Scikit-Learn', 'scikit learn', 'sklearn'],
  TensorFlow: ['TensorFlow', 'TF'],
  'React Native': ['React Native', 'RN'],
  'Accessibility (a11y)': ['Accessibility (a11y)', 'Accessibility', 'a11y'],
  Microservices: ['Microservices', 'micro-services', 'micro services', 'microservice'],
  'State Management': ['State Management', 'state-management'],
  'System Design': ['System Design', 'systems design'],
  'Unit Testing': ['Unit Testing', 'unit tests', 'unit test'],
  Go: ['Go', 'Golang'],
  'Spring Boot': ['Spring Boot', 'SpringBoot'],
  'A/B Testing': ['A/B Testing', 'AB testing', 'A/B tests'],
  'SSL/TLS': ['SSL/TLS', 'SSL', 'TLS'],
  'Hugging Face': ['Hugging Face', 'HuggingFace'],
  'Performance Optimization': ['Performance Optimization', 'performance optimisation'],
  'Web Vitals': ['Web Vitals', 'Core Web Vitals'],
  'SQL Optimization': ['SQL Optimization', 'query optimization', 'SQL optimisation'],
  'Model Deployment': ['Model Deployment', 'model serving'],
  'Go-to-Market': ['Go-to-Market', 'GTM'],
  OKRs: ['OKRs', 'OKR'],
  KPIs: ['KPIs', 'KPI'],
  Python: ["Python"],
  Java: ["Java"],
  "C++": ["C++"],
  "C#": ["C#", "C Sharp"],
  C: ["C programming", "C language"],
  R: ["R programming", "R language"],
  PHP: ["PHP"],
  Ruby: ["Ruby"],
  Rust: ["Rust"],
  Scala: ["Scala"],
  Perl: ["Perl"],
  MATLAB: ["MATLAB"],
  SQL: ["SQL"],
  NoSQL: ["NoSQL"],
  Bash: ["Bash", "shell scripting"],
  PowerShell: ["PowerShell"],
  "Objective-C": ["Objective-C", "ObjC"],
  Dart: ["Dart"],
  Angular: ["Angular", "AngularJS"],
  "Vue.js": ["Vue.js", "VueJS", "Vue"],
  Svelte: ["Svelte"],
  Redux: ["Redux"],
  Zustand: ["Zustand"],
  Webpack: ["Webpack"],
  Vite: ["Vite"],
  Babel: ["Babel"],
  Sass: ["Sass", "SCSS"],
  Less: ["Less CSS"],
  Bootstrap: ["Bootstrap"],
  "Material UI": ["Material UI", "MUI"],
  "Chakra UI": ["Chakra UI", "Chakra"],
  "Responsive Design": ["Responsive Design", "responsive web design"],
  SEO: ["SEO", "search engine optimization"],
  PWA: ["PWA", "Progressive Web Apps", "Progressive Web App"],
  "Three.js": ["Three.js", "ThreeJS"],
  "D3.js": ["D3.js", "D3"],
  jQuery: ["jQuery"],
  Figma: ["Figma"],
  Django: ["Django"],
  Flask: ["Flask"],
  FastAPI: ["FastAPI", "Fast API"],
  Laravel: ["Laravel"],
  "Ruby on Rails": ["Ruby on Rails", "Rails"],
  "ASP.NET": ["ASP.NET"],
  ".NET": [".NET", "dotnet", "DotNet"],
  NestJS: ["NestJS", "Nest.js"],
  Koa: ["Koa", "Koa.js"],
  gRPC: ["gRPC"],
  WebSockets: ["WebSockets", "WebSocket", "Socket.io", "socketio"],
  Kafka: ["Kafka", "Apache Kafka"],
  RabbitMQ: ["RabbitMQ"],
  Redis: ["Redis"],
  Elasticsearch: ["Elasticsearch", "Elastic Search"],
  OAuth: ["OAuth", "OAuth2", "OAuth 2.0"],
  JWT: ["JWT", "JSON Web Tokens", "JSON Web Token"],
  MySQL: ["MySQL"],
  SQLite: ["SQLite"],
  MariaDB: ["MariaDB"],
  DynamoDB: ["DynamoDB"],
  Cassandra: ["Cassandra", "Apache Cassandra"],
  Firebase: ["Firebase"],
  Supabase: ["Supabase"],
  Prisma: ["Prisma"],
  Snowflake: ["Snowflake"],
  BigQuery: ["BigQuery", "Google BigQuery"],
  Redshift: ["Redshift", "Amazon Redshift"],
  ClickHouse: ["ClickHouse"],
  Azure: ["Azure", "Microsoft Azure"],
  GCP: ["GCP", "Google Cloud Platform", "Google Cloud"],
  Terraform: ["Terraform"],
  Ansible: ["Ansible"],
  Jenkins: ["Jenkins"],
  "GitHub Actions": ["GitHub Actions"],
  "GitLab CI": ["GitLab CI", "GitLab CI/CD"],
  CircleCI: ["CircleCI"],
  Prometheus: ["Prometheus"],
  Grafana: ["Grafana"],
  Helm: ["Helm"],
  ArgoCD: ["ArgoCD", "Argo CD"],
  CloudFormation: ["CloudFormation", "AWS CloudFormation"],
  "AWS Lambda": ["AWS Lambda", "Lambda functions"],
  EC2: ["EC2", "Amazon EC2"],
  S3: ["Amazon S3", "S3 buckets"],
  Linux: ["Linux"],
  Nginx: ["Nginx"],
  Docker: ["Docker"],
  "Site Reliability": ["Site Reliability", "SRE"],
  Networking: ["Networking", "computer networking"],
  Security: ["Security", "cybersecurity", "cyber security"],
  Git: ["Git"],
  GitHub: ["GitHub"],
  GitLab: ["GitLab"],
  "Azure DevOps": ["Azure DevOps"],
  Pandas: ["Pandas"],
  NumPy: ["NumPy", "Numpy"],
  PyTorch: ["PyTorch"],
  Keras: ["Keras"],
  "Deep Learning": ["Deep Learning"],
  "Neural Networks": ["Neural Networks", "neural network"],
  NLP: ["NLP", "Natural Language Processing"],
  "Computer Vision": ["Computer Vision"],
  "Feature Engineering": ["Feature Engineering"],
  "Data Visualization": ["Data Visualization", "data visualisation"],
  Jupyter: ["Jupyter", "Jupyter Notebook"],
  Statistics: ["Statistics", "statistical analysis"],
  "ETL Pipelines": ["ETL Pipelines", "ETL pipeline", "ETL"],
  "Apache Spark": ["Apache Spark", "Spark"],
  Hadoop: ["Hadoop", "Apache Hadoop"],
  Airflow: ["Airflow", "Apache Airflow"],
  dbt: ["dbt"],
  Databricks: ["Databricks"],
  Tableau: ["Tableau"],
  "Power BI": ["Power BI", "PowerBI"],
  Looker: ["Looker"],
  Excel: ["Excel", "Microsoft Excel"],
  MLOps: ["MLOps"],
  MLflow: ["MLflow"],
  LLMs: ["LLMs", "LLM", "Large Language Models", "Large Language Model"],
  RAG: ["RAG", "Retrieval-Augmented Generation", "Retrieval Augmented Generation"],
  LangChain: ["LangChain"],
  "OpenAI API": ["OpenAI API", "OpenAI"],
  "Prompt Engineering": ["Prompt Engineering"],
  "Vector Databases": ["Vector Databases", "vector database", "vector DB"],
  Pinecone: ["Pinecone"],
  FAISS: ["FAISS"],
  BERT: ["BERT"],
  "Fine-Tuning": ["Fine-Tuning", "fine tuning", "finetuning"],
  "Generative AI": ["Generative AI", "GenAI", "Gen AI"],
  Flutter: ["Flutter"],
  Swift: ["Swift"],
  Kotlin: ["Kotlin"],
  iOS: ["iOS"],
  Android: ["Android"],
  Xcode: ["Xcode"],
  SwiftUI: ["SwiftUI"],
  "Jetpack Compose": ["Jetpack Compose"],
  Gradle: ["Gradle"],
  "Push Notifications": ["Push Notifications", "push notification"],
  Jest: ["Jest"],
  Cypress: ["Cypress"],
  Playwright: ["Playwright"],
  Selenium: ["Selenium"],
  Pytest: ["Pytest", "pytest"],
  JUnit: ["JUnit"],
  Mocha: ["Mocha"],
  Vitest: ["Vitest"],
  Postman: ["Postman"],
  "Test Automation": ["Test Automation", "automated testing"],
  "API Testing": ["API Testing"],
  "Integration Testing": ["Integration Testing", "integration tests"],
  "Performance Testing": ["Performance Testing", "load testing"],
  TDD: ["TDD", "test-driven development", "test driven development"],
  BDD: ["BDD", "behavior-driven development", "behaviour-driven development"],
  "Penetration Testing": ["Penetration Testing", "pentesting", "pen testing"],
  OWASP: ["OWASP"],
  "Vulnerability Assessment": ["Vulnerability Assessment"],
  "Network Security": ["Network Security"],
  Encryption: ["Encryption"],
  IAM: ["IAM", "identity and access management"],
  SIEM: ["SIEM"],
  Agile: ["Agile"],
  Scrum: ["Scrum"],
  Kanban: ["Kanban"],
  Jira: ["Jira"],
  Confluence: ["Confluence"],
  "Product Roadmap": ["Product Roadmap", "roadmapping"],
  "Stakeholder Management": ["Stakeholder Management"],
  "User Research": ["User Research"],
  "Competitive Analysis": ["Competitive Analysis"],
  "Sprint Planning": ["Sprint Planning"],
  "Data Analysis": ["Data Analysis", "data analytics"],
  "Data Structures": ["Data Structures"],
  Algorithms: ["Algorithms"],
};
// Short/ambiguous aliases only count with exact casing (JS, TS, ML, TF, RN, Go).
const CASE_SENSITIVE_ALIASES = new Set(['JS', 'TS', 'ML', 'TF', 'RN', 'Go', 'LLM', 'RAG']);

const PHONE_PATTERNS = [
  /\+91[\s-]?[6-9]\d{4}[\s-]?\d{5}\b/,
  /\+1[\s.-]?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b/,
  /\+\d{1,3}[\s-]\d{4,5}[\s-]\d{4,6}\b/,
  /(?<![\d+])[6-9]\d{4}[\s-]\d{5}(?!\d)/,
  /(?<![\d+])[6-9]\d{9}(?!\d)/,
  /(?<![\d+])\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?!\d)/,
];

const ACHIEVEMENT_CONTEXT = new Set([
  'users', 'clients', 'customers', 'latency', 'revenue', 'cost', 'conversion',
  'coverage', 'uptime', 'defects', 'sessions', 'messages', 'resumes', 'schedule',
  'turnaround', 'performance', 'reliability', 'delivery', 'retention', 'sales',
  'time', 'hours', 'requests', 'accuracy', 'errors', 'failures', 'growth',
]);

const METRIC_REGEX = /(\b\d+(\.\d+)?%|\$\s?\d+([,\.]\d+)?\s?[kKmMbB]?|\b\d+\s?(k|K|M|B|x|X)\b|\b\d{2,}\+?\s?(users|clients|requests|ms|qps|rps|seconds|hours|minutes|teams|engineers|stores|endpoints|stars|resumes|messages|sessions|features)\b)/gi;

// Python round() is banker's rounding; mirror it for score parity.
function pyRound(x) {
  const floor = Math.floor(x);
  const diff = x - floor;
  if (diff > 0.5) return floor + 1;
  if (diff < 0.5) return floor;
  return floor % 2 === 0 ? floor : floor + 1;
}

function escapeRegExp(s) {
  return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

const _aliasRegexCache = new Map();
function aliasRegex(alias) {
  if (!_aliasRegexCache.has(alias)) {
    const body = escapeRegExp(alias).replace(/\\ /g, '[\\s-]+').replace(/\\-/g, '[\\s-]');
    const flags = CASE_SENSITIVE_ALIASES.has(alias) ? 'g' : 'gi';
    _aliasRegexCache.set(alias, new RegExp(`(?<![A-Za-z0-9+#.])${body}(?![A-Za-z0-9+#])`, flags));
  }
  return _aliasRegexCache.get(alias);
}

function keywordLineMatches(line, keyword) {
  const spans = [];
  for (const alias of KEYWORD_ALIASES[keyword] || [keyword]) {
    for (const m of line.matchAll(aliasRegex(alias))) {
      const span = [m.index, m.index + m[0].length];
      if (!spans.some(([s, e]) => span[0] < e && s < span[1])) spans.push(span);
    }
  }
  return spans;
}

function detectSectionHeading(line) {
  let cleaned = line.trim().replace(/^[#*_> ]+|[#*_> ]+$/g, '').trim();
  cleaned = cleaned.replace(/^[-•*–]\s*/, '').replace(/^\d+[.)]\s*/, '');
  if (!cleaned || cleaned.length > 48 || cleaned.split(/\s+/).length > 5) return null;
  const normalized = cleaned.replace(/[:\-–]+$/, '').trim().toLowerCase().replace(/\s+/g, ' ');
  for (const [section, aliases] of Object.entries(SECTION_ALIASES)) {
    if (aliases.includes(normalized)) return section;
  }
  return null;
}

function annotatedLines(text) {
  const out = [];
  let section = null;
  for (const raw of (text || '').split(/\r?\n/)) {
    const heading = detectSectionHeading(raw);
    if (heading) { section = heading; continue; }
    const line = raw.trim().replace(/^[•\-*– ]+|[•\-*– ]+$/g, '').trim();
    if (line) out.push([line, section]);
  }
  return out;
}

function lineWords(line) {
  return line.toLowerCase().match(/[a-z][a-z'-]*/g) || [];
}

function verbsInLine(line) {
  return lineWords(line).filter((w) => STRONG_VERBS.has(w));
}

function isListOnly(line, section) {
  const words = lineWords(line);
  const verbs = verbsInLine(line);
  if (section === 'skills' && !(words.length >= 10 && verbs.length)) return true;
  if ((line.match(/,/g) || []).length >= 3 && !verbs.length) return true;
  if (verbs.length >= 4 && words.length < 20) return true;
  const tokens = line.split(/\s+/).filter(Boolean);
  if (tokens.length) {
    const numericRatio = tokens.filter((t) => /\d/.test(t)).length / tokens.length;
    if (numericRatio >= 0.35) return true;
    const techShaped = tokens.filter((t) => /^[A-Z]/.test(t.replace(/^[,;|]+|[,;|]+$/g, '')) || /[./+#]/.test(t)).length;
    if (!verbs.length && tokens.length >= 6 && techShaped / tokens.length >= 0.55) return true;
  }
  if (!verbs.length && (line.match(/\d+(?:\.\d+)?%|\$\s?\d+|\b\d+\s?(?:users|ms|x)\b/gi) || []).length >= 3) return true;
  return false;
}

function isSubstantive(line, section) {
  return lineWords(line).length >= 6 && !isListOnly(line, section);
}
// --- Phase 2: JD must-have vs preferred skill matching ---
// KEYWORD_ALIASES doubles as the known-skills dictionary (210 canonical skills).
// Mirrors extract_jd_skills in ml-service/ats_scorer.py; keep in parity.
const JD_MUST_CUES = [
  'must[-\\s]?haves?', 'must have', 'you must',
  'minimum qualifications', 'required qualifications',
  'key requirements', 'core requirements', 'requirements?',
  'required', 'essential', 'mandatory',
  'strong experience (?:in|with)', 'proficiency in', 'proficient in',
];
const JD_PREFERRED_CUES = [
  'nice[-\\s]?to[-\\s]?haves?', 'good to have',
  'preferred qualifications', 'preferred',
  'bonus(?: points)?', 'a plus', 'plus(?=\\s*:)',
  'desirable', 'familiarity with',
];
const JD_CUE_REGEXES = [
  ...JD_MUST_CUES.map((p) => [new RegExp(`\\b${p}\\b`, 'gi'), 'must']),
  ...JD_PREFERRED_CUES.map((p) => [new RegExp(`\\b${p}\\b`, 'gi'), 'preferred']),
];
const JD_GENERIC_HEADINGS = [
  'about', 'responsibilities', 'what you', 'what we', 'benefits', 'perks',
  'compensation', 'how to apply', 'equal opportunity', 'overview', 'the role',
  'job description', 'who we are', 'location', 'salary', 'interview process',
  'our team', 'company overview', 'day to day', 'your role', 'the opportunity',
];

function jdCueMatches(line) {
  const found = [];
  for (const [regex, cls] of JD_CUE_REGEXES) {
    for (const m of line.matchAll(regex)) found.push([m.index, m.index + m[0].length, cls]);
  }
  found.sort((a, b) => (b[1] - b[0]) - (a[1] - a[0]) || a[0] - b[0]);
  const accepted = [];
  for (const cue of found) {
    if (!accepted.some(([s, e]) => cue[0] < e && s < cue[1])) accepted.push(cue);
  }
  return accepted.sort((a, b) => a[0] - b[0]);
}

// Known skills in a segment: [[skill, mentionCount]] in first-mention order.
// Overlapping matches across skills resolve to the longest span, so
// 'React Native' yields React Native (not React).
function extractSkills(segment) {
  const spans = [];
  for (const skill of Object.keys(KEYWORD_ALIASES)) {
    for (const [start, end] of keywordLineMatches(segment, skill)) spans.push([start, end, skill]);
  }
  spans.sort((a, b) => (b[1] - b[0]) - (a[1] - a[0]) || a[0] - b[0]);
  const accepted = [];
  for (const span of spans) {
    if (!accepted.some(([s, e]) => span[0] < e && s < span[1])) accepted.push(span);
  }
  accepted.sort((a, b) => a[0] - b[0]);
  const counts = {};
  const order = [];
  for (const [, , skill] of accepted) {
    if (!(skill in counts)) { counts[skill] = 0; order.push(skill); }
    counts[skill] += 1;
  }
  return order.map((skill) => [skill, counts[skill]]);
}

// Classify JD skills as must-have vs preferred. Must-have wins if a skill
// appears in both. Unclassified mentions are ignored when the JD has explicit
// cues; with no cues at all, every extracted skill is must-have, weighted by
// mention frequency: weight = 1 + 0.5 * (min(mentions, 4) - 1).
function extractJdSkills(jobDescription) {
  const mentions = {};
  const mentionOrder = [];
  const classified = {};
  const mustOrder = [];
  let preferredOrder = [];
  let section = null;

  const classify = (skill, cls) => {
    if (classified[skill] === 'must') return;
    if (cls === 'must') {
      classified[skill] = 'must';
      mustOrder.push(skill);
      preferredOrder = preferredOrder.filter((s) => s !== skill);
    } else if (!(skill in classified)) {
      classified[skill] = 'preferred';
      preferredOrder.push(skill);
    }
  };

  for (const raw of (jobDescription || '').split(/\r?\n/)) {
    let line = raw.trim().replace(/^[#*_> ]+|[#*_> ]+$/g, '').trim();
    line = line.replace(/^[-•*–]\s*/, '').trim();
    if (!line) continue;
    for (const [skill, count] of extractSkills(line)) {
      if (!(skill in mentions)) { mentions[skill] = 0; mentionOrder.push(skill); }
      mentions[skill] += count;
    }

    const cues = jdCueMatches(line);
    if (!cues.length) {
      const normalized = line.replace(/[:\-–]+$/, '').trim().toLowerCase();
      if (line.split(/\s+/).length <= 6
        && JD_GENERIC_HEADINGS.some((h) => normalized === h || normalized.startsWith(`${h} `))) {
        section = null;
        continue;
      }
      if (line.endsWith(':') && line.split(/\s+/).length <= 4 && !extractSkills(line).length) {
        section = null;
        continue;
      }
      if (section) for (const [skill] of extractSkills(line)) classify(skill, section);
      continue;
    }

    const lineClassified = [];
    for (const clause of line.split(/(?<=[.;])\s+/)) {
      const clauseCues = jdCueMatches(clause);
      if (!clauseCues.length) continue;
      const segments = [[null, clause.slice(0, clauseCues[0][0])]];
      clauseCues.forEach(([start, end, cls], i) => {
        const segEnd = i + 1 < clauseCues.length ? clauseCues[i + 1][0] : clause.length;
        segments.push([cls, clause.slice(end, segEnd)]);
      });
      const segSkills = segments.map(([, seg]) => extractSkills(seg));
      segments.forEach(([cls], i) => {
        if (cls === null) return;
        let skills = segSkills[i].map(([s]) => s);
        if (!skills.length && i > 0 && segments[i - 1][0] === null) {
          // Trailing cue: 'React experience is required', 'GraphQL is a plus'.
          skills = segSkills[i - 1].map(([s]) => s);
        }
        for (const skill of skills) { classify(skill, cls); lineClassified.push(skill); }
      });
    }
    // A cue line naming no skills is a section heading ('Requirements:').
    if (!lineClassified.length && line.split(/\s+/).length <= 8) {
      section = cues[cues.length - 1][2];
    }
  }

  if (Object.keys(classified).length) {
    const weights = {};
    for (const s of [...mustOrder, ...preferredOrder]) weights[s] = 1.0;
    return {
      mustHave: mustOrder, preferred: preferredOrder, weights, mentions,
      classificationSource: 'explicit-cues',
    };
  }
  if (mentionOrder.length) {
    const weights = {};
    for (const s of mentionOrder) weights[s] = 1.0 + 0.5 * (Math.min(mentions[s], 4) - 1);
    return {
      mustHave: mentionOrder, preferred: [], weights, mentions,
      classificationSource: 'mention-frequency',
    };
  }
  return {
    mustHave: [], preferred: [], weights: {}, mentions: {},
    classificationSource: 'none',
  };
}

// Phase 1 context credit for one skill: demonstrated in experience/projects
// (1.0) > substantive mention (0.8) > short mention (0.6) > list-only (0.4).
function skillResumeCredit(lines, skill) {
  let best = 0;
  let occurrences = 0;
  for (const [line, section] of lines) {
    const spans = keywordLineMatches(line, skill);
    if (!spans.length) continue;
    occurrences += spans.length;
    let credit;
    if (isSubstantive(line, section) && (section === 'experience' || section === 'projects' || verbsInLine(line).length)) credit = 1.0;
    else if (isSubstantive(line, section)) credit = 0.8;
    else if (isListOnly(line, section)) credit = 0.4;
    else credit = 0.6;
    best = Math.max(best, credit);
  }
  return [best, occurrences];
}

// Relevance cap from must-have coverage (0-1): below 50% coverage relevance
// is capped at 45; from 50% the cap rises linearly (75% -> 70, 90% -> 85);
// 100 only with full must-have coverage.
function mustHaveCap(mustCoverage) {
  if (mustCoverage >= 1.0) return 100.0;
  if (mustCoverage < 0.5) return 45.0;
  return 45.0 + (mustCoverage - 0.5) * 100.0;
}


function roleKeyFor(targetRole) {
  const r = (targetRole || '').toLowerCase();
  if (r.includes('front')) return 'frontend';
  if (r.includes('back')) return 'backend';
  if (r.includes('mobile') || r.includes('ios') || r.includes('android') || r.includes('flutter')) return 'mobile';
  if (r.includes('security') || r.includes('cyber') || r.includes('pentest') || r.includes('infosec')) return 'security';
  if (r.includes('qa') || r.includes('test') || r.includes('quality') || r.includes('sdet')) return 'qa';
  if ((r.includes('product') && r.includes('manager')) || r.includes('product owner')) return 'product manager';
  if (r.includes('devops') || r.includes('cloud') || r.includes('sre') || r.includes('platform')) return 'devops';
  if (r.includes('machine') || r.includes('artificial') || /\bml\b/.test(r) || r.trim().startsWith('ai ')) return 'machine learning';
  if (r.includes('data')) return 'data science';
  return 'full stack';
}

function runNodeFallbackAtsScore(resumeText, targetRole = 'Full Stack Developer', jobDescription = '') {
  const text = resumeText || '';
  const words = text.trim().split(/\s+/).filter(Boolean);
  const wordCount = text.trim() ? words.length : 0;
  const lines = annotatedLines(text);

  // 1. Parseability (heading-aware sections, Indian/international phones, no floor)
  const hasEmail = /[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/.test(text);
  const hasPhone = PHONE_PATTERNS.some((p) => p.test(text));
  const hasLinkedin = /linkedin\.com\/in\/[a-zA-Z0-9_-]+/i.test(text);
  const hasGithub = /github\.com\/[a-zA-Z0-9_-]+/i.test(text);
  const sections = Object.fromEntries(Object.keys(SECTION_ALIASES).map((k) => [k, false]));
  for (const raw of text.split(/\r?\n/)) {
    const heading = detectSectionHeading(raw);
    if (heading) sections[heading] = true;
  }
  const secCount = Object.values(sections).filter(Boolean).length;
  let parseScore = (hasEmail ? 20 : 0) + (hasPhone ? 15 : 0) + (hasLinkedin || hasGithub ? 15 : 0) + secCount * 8;
  if (wordCount >= 400 && wordCount <= 1100) parseScore += 10;
  else if (wordCount >= 250 && wordCount <= 1400) parseScore += 5;
  parseScore = Math.min(100, parseScore);

  // 2. Quantified impact: full credit only inside achievement bullets.
  const metricSamples = [];
  const seenMetrics = new Set();
  let creditedMetrics = 0;
  let bareListMetrics = 0;
  const seenLines = new Set();
  for (const [line, section] of lines) {
    const normLine = lineWords(line).join(' ');
    const isDuplicateLine = seenLines.has(normLine);
    seenLines.add(normLine);
    const found = [];
    for (const m of line.matchAll(METRIC_REGEX)) {
      const val = m[0].trim();
      if (!found.some((f) => f.toLowerCase() === val.toLowerCase())) found.push(val);
    }
    if (!found.length) continue;
    const lineWordList = lineWords(line);
    const substantive = isSubstantive(line, section);
    let factor;
    if (substantive && verbsInLine(line).length) factor = 1.0;
    else if (substantive && lineWordList.some((w) => ACHIEVEMENT_CONTEXT.has(w))) factor = 0.7;
    else if (substantive) factor = 0.4;
    else { factor = 0.12; bareListMetrics += found.length; }
    found.forEach((val, i) => {
      let credit = i < 2 ? factor : 0.05;
      if (isDuplicateLine) credit *= 0.05;
      else if (seenMetrics.has(val.toLowerCase())) credit *= 0.25;
      else { seenMetrics.add(val.toLowerCase()); metricSamples.push(val); }
      creditedMetrics += credit;
    });
  }
  creditedMetrics = Math.min(creditedMetrics, 10);
  const impactScore = creditedMetrics > 0 ? pyRound(100 * (1 - Math.exp(-0.45 * creditedMetrics))) : 0;

  // 3. Action verbs: full credit only in substantive bullets, capped per line.
  const foundVerbs = new Set();
  const creditedVerbSet = new Set();
  let creditedVerbs = 0;
  let listVerbCredit = 0;
  for (const [line, section] of lines) {
    const lineVerbs = [...new Set(verbsInLine(line))];
    lineVerbs.forEach((v) => foundVerbs.add(v));
    if (isSubstantive(line, section)) {
      lineVerbs.forEach((v, i) => {
        if (creditedVerbSet.has(v)) return;
        creditedVerbSet.add(v);
        creditedVerbs += i < 2 ? 1.0 : 0.1;
      });
    } else {
      for (const v of lineVerbs) {
        if (!creditedVerbSet.has(v) && listVerbCredit < 0.8) {
          creditedVerbSet.add(v);
          listVerbCredit += 0.12;
        }
      }
    }
  }
  creditedVerbs = Math.min(creditedVerbs + listVerbCredit, 10);
  let weakPhrasesCount = 0;
  for (const wp of WEAK_PHRASES) weakPhrasesCount += (text.match(wp) || []).length;
  const verbBase = creditedVerbs > 0 ? pyRound(100 * (1 - Math.exp(-0.32 * creditedVerbs))) : 0;
  const actionScore = Math.max(0, Math.min(100, verbBase - weakPhrasesCount * 8));

  // 4. Role relevance. Phase 2: when the JD names extractable skills, JD
  // coverage drives relevance (must-have 70% / preferred 30%, renormalized
  // if only one class present, missing must-haves cap the score). Otherwise
  // Phase 1 taxonomy behavior, unchanged.
  const jd = jobDescription ? extractJdSkills(jobDescription) : null;
  const jdMode = Boolean(jd && (jd.mustHave.length || jd.preferred.length));
  const matchedKeywords = [];
  const missingKeywords = [];
  let keywordCredit = 0;
  let listOnlyMatched = 0;
  let excessOccurrences = 0;
  let jdMatch = {
    mustHave: [], preferred: [],
    matchedMustHave: [], missingMustHave: [],
    matchedPreferred: [], missingPreferred: [],
    mustHaveCoverage: null, preferredCoverage: null,
    perSkillCredit: {}, classificationSource: 'none',
  };
  let relevanceScore;

  if (jdMode) {
    const credits = {};
    for (const skill of [...jd.mustHave, ...jd.preferred]) {
      const [best, occurrences] = skillResumeCredit(lines, skill);
      credits[skill] = best;
      excessOccurrences += Math.max(0, occurrences - 2);
      keywordCredit += best;
      if (best > 0) {
        matchedKeywords.push(skill);
        if (best <= 0.4) listOnlyMatched += 1;
      } else {
        missingKeywords.push(skill);
      }
    }
    const coverage = (skills) => {
      if (!skills.length) return null;
      const totalWeight = skills.reduce((sum, s) => sum + jd.weights[s], 0);
      const earned = skills.reduce((sum, s) => sum + jd.weights[s] * credits[s], 0);
      return totalWeight ? earned / totalWeight : 0;
    };
    const mustCov = coverage(jd.mustHave);
    const prefCov = coverage(jd.preferred);
    let raw;
    if (mustCov !== null && prefCov !== null) raw = 100 * (0.7 * mustCov + 0.3 * prefCov);
    else if (mustCov !== null) raw = 100 * mustCov;
    else raw = 100 * prefCov;
    relevanceScore = pyRound(raw);
    if (mustCov !== null) relevanceScore = Math.min(relevanceScore, pyRound(mustHaveCap(mustCov)));
    jdMatch = {
      mustHave: jd.mustHave,
      preferred: jd.preferred,
      matchedMustHave: jd.mustHave.filter((s) => credits[s] > 0),
      missingMustHave: jd.mustHave.filter((s) => credits[s] === 0),
      matchedPreferred: jd.preferred.filter((s) => credits[s] > 0),
      missingPreferred: jd.preferred.filter((s) => credits[s] === 0),
      mustHaveCoverage: mustCov !== null ? pyRound(mustCov * 1000) / 10 : null,
      preferredCoverage: prefCov !== null ? pyRound(prefCov * 1000) / 10 : null,
      perSkillCredit: Object.fromEntries(
        [...jd.mustHave, ...jd.preferred].map((s) => [s, credits[s]]),
      ),
      classificationSource: jd.classificationSource,
    };
  } else {
    const expected = ROLE_KEYWORDS[roleKeyFor(targetRole)] || ROLE_KEYWORDS['full stack'];
    for (const kw of expected) {
      const [best, occurrences] = skillResumeCredit(lines, kw);
      excessOccurrences += Math.max(0, occurrences - 2);
      if (best > 0) {
        matchedKeywords.push(kw);
        keywordCredit += best;
        if (best <= 0.4) listOnlyMatched += 1;
      } else {
        missingKeywords.push(kw);
      }
    }
    relevanceScore = pyRound((100 * keywordCredit) / Math.max(1, expected.length));
  }
  const listOnlyKeywordRatio = matchedKeywords.length ? listOnlyMatched / matchedKeywords.length : 0;
  if (listOnlyKeywordRatio >= 0.7) relevanceScore = Math.min(relevanceScore, 45);
  relevanceScore = Math.max(0, relevanceScore - Math.min(20, pyRound(excessOccurrences * 1.5)));

  // 5. Clarity: scaled by substance, repetition/filler penalized, no floor.
  const firstPersonCount = (text.match(/\b(i|me|my|mine|myself)\b/gi) || []).length;
  let buzzwordCount = 0;
  for (const bw of BUZZWORDS) buzzwordCount += (text.match(bw) || []).length;
  let clarityBase;
  if (wordCount === 0) clarityBase = 0;
  else if (wordCount < 30) clarityBase = 15;
  else if (wordCount < 80) clarityBase = 35;
  else if (wordCount < 150) clarityBase = 55;
  else if (wordCount < 250) clarityBase = 75;
  else if (wordCount > 1600) clarityBase = 85;
  else clarityBase = 100;
  let clarityScore = clarityBase - Math.min(35, firstPersonCount * 7) - Math.min(35, buzzwordCount * 10);
  const allWords = lineWords(text);
  if (wordCount >= 200 && allWords.length) {
    const uniqueRatio = new Set(allWords).size / allWords.length;
    if (uniqueRatio < 0.35) clarityScore -= Math.min(25, pyRound((0.35 - uniqueRatio) * 100));
  }
  const normLines = lines.map(([l]) => lineWords(l).join(' ')).filter((l) => l.split(' ').length > 3);
  if (normLines.length) {
    const duplicateFraction = 1 - new Set(normLines).size / normLines.length;
    clarityScore -= Math.min(30, pyRound(duplicateFraction * 60));
  }
  clarityScore = Math.max(0, Math.min(100, clarityScore));

  const overallScore = Math.max(0, Math.min(100, pyRound(
    parseScore * 0.20 + impactScore * 0.25 + actionScore * 0.20
    + relevanceScore * 0.25 + clarityScore * 0.10,
  )));

  let grade = 'Needs Work';
  let status = 'At Risk — Substantial ATS Gaps Detected';
  if (overallScore >= 90) { grade = 'A+'; status = 'ATS Leader — High Interview Probability'; }
  else if (overallScore >= 80) { grade = 'A'; status = 'Strong Match — Passes Most Filters'; }
  else if (overallScore >= 70) { grade = 'B'; status = 'Competitive — Minor Optimizations Needed'; }
  else if (overallScore >= 55) { grade = 'C'; status = 'Borderline — Risk of Automated Filtering'; }

  const criticalFixes = [];
  const positiveSignals = [];
  if (jdMatch.missingMustHave.length) {
    criticalFixes.push(`Missing must-have skill(s) for this job: ${jdMatch.missingMustHave.join(', ')}. Add evidence of these in experience/projects, or expect automated filtering.`);
  }
  if (!hasEmail) criticalFixes.push('Missing or unparseable email address in contact header.');
  if (!hasPhone) criticalFixes.push('Missing phone number for recruiter outreach.');
  if (secCount < 3) criticalFixes.push(`Only ${secCount}/5 standard section headers detected. Use standard titles (Experience, Education, Skills, Projects).`);
  if (creditedMetrics < 3) criticalFixes.push(`Only ${Math.round(creditedMetrics * 100) / 100} credited quantified metrics found in achievement bullets. Add numbers with outcomes, not bare metric lists.`);
  if (weakPhrasesCount > 1) criticalFixes.push(`Found ${weakPhrasesCount} passive phrases (e.g. 'responsible for'). Replace with assertive executive verbs.`);
  if (firstPersonCount > 2) criticalFixes.push(`Found ${firstPersonCount} first-person pronouns ('I', 'me', 'my'). Technical resumes should use concise 3rd-person phrasing.`);
  if (wordCount < 250) criticalFixes.push(`Resume is very brief (${wordCount} words). Aim for 400-900 words to provide adequate keyword density.`);

  if (hasLinkedin) positiveSignals.push('LinkedIn profile link properly detected.');
  if (hasGithub) positiveSignals.push('GitHub / portfolio link detected.');
  if (creditedMetrics >= 5) positiveSignals.push(`Excellent quantifiable impact: ${Math.round(creditedMetrics * 100) / 100} credited metrics in achievement bullets.`);
  if (creditedVerbs >= 8) positiveSignals.push(`High-impact vocabulary: ${foundVerbs.size} strong action verbs used in achievement bullets.`);
  if (jdMatch.mustHave.length && !jdMatch.missingMustHave.length) positiveSignals.push('All must-have skills for this job are evidenced in the resume.');
  if (matchedKeywords.length >= 6) positiveSignals.push(`Strong keyword alignment: ${matchedKeywords.length} core domain competencies matched.`);

  return {
    overallScore,
    grade,
    status,
    wordCount,
    dimensions: {
      parseability: { score: parseScore, weight: '20%', label: 'Formatting & Parseability' },
      quantifiedImpact: { score: impactScore, weight: '25%', label: 'Google X-Y-Z Quantified Impact' },
      actionVerbs: { score: actionScore, weight: '20%', label: 'Action Verb Strength' },
      roleRelevance: { score: relevanceScore, weight: '25%', label: 'Skill & Keyword Relevance' },
      clarityAudit: { score: clarityScore, weight: '10%', label: 'Clarity & Red Flag Audit' },
    },
    criticalFixes: criticalFixes.slice(0, 5),
    positiveSignals: positiveSignals.slice(0, 5),
    metricsDetected: metricSamples.slice(0, 8),
    actionVerbsUsed: [...foundVerbs].sort().slice(0, 10),
    missingKeywords: missingKeywords.slice(0, 8),
    matchedKeywords: matchedKeywords.slice(0, 12),
    jdMatch,
    antiGaming: {
      listOnlyKeywordRatio: Math.round(listOnlyKeywordRatio * 100) / 100,
      bareListMetrics,
      creditedMetrics: Math.round(creditedMetrics * 100) / 100,
      creditedVerbs: Math.round(creditedVerbs * 100) / 100,
    },
    engine: 'SkillForge ATS Engine v2.2 (Structural Fallback, JD Must-Have Matching)',
  };
}

async function scoreResumeAts({ resumeText, targetRole, jobDescription }) {
  // 1. Try dedicated ML microservice
  try {
    const mlResult = await mlServiceClient.checkAtsScore(resumeText, targetRole, jobDescription);
    if (mlResult && mlResult.overallScore != null) {
      return mlResult;
    }
  } catch (err) {
    // Continue to fallback
  }

  // 2. Offline fallback
  return runNodeFallbackAtsScore(resumeText, targetRole, jobDescription);
}

module.exports = { scoreResumeAts, runNodeFallbackAtsScore, extractJdSkills };
