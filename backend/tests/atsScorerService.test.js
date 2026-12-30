// Phase 1 ATS accuracy tests (node:test, no new dependencies).
// Run: npm test   (from backend/)
const test = require('node:test');
const assert = require('node:assert/strict');
const { runNodeFallbackAtsScore } = require('../services/atsScorerService');

const ROLE = "Full Stack Developer";
const JD = "Full stack developer with React, Node.js, TypeScript, PostgreSQL, REST APIs, Docker, AWS and CI/CD experience.";
const SAMPLES = {
  "strong": "Saiyam Rajput\nsaiyamrajput71@gmail.com | +91 98765 43210 | linkedin.com/in/saiyam-rajput | github.com/Rajputsaiyam\nProfessional Summary\nFull-stack developer who built production web platforms for startups and shipped AI features used by real customers across India.\nExperience\n- Architected a React and Node.js CRM dashboard with TypeScript that reduced manual lead follow-up time by 42% for 12000 users.\n- Engineered REST APIs and GraphQL endpoints with PostgreSQL and MongoDB, cutting average API latency from 480ms to 190ms.\n- Deployed Docker services on AWS with CI/CD pipelines and automated rollback checks, reducing release failures by 35%.\n- Implemented Next.js server rendering and state management improvements that increased conversion by 18% across 25000 sessions.\n- Designed microservices for notifications and billing, improving system design reliability to 99.9% uptime over 6 months.\n- Automated unit testing with Jest and integration checks, raising coverage to 87% and reducing production defects by 31%.\n- Optimized database queries and caching layers, decreasing dashboard load time by 55% for enterprise client teams.\n- Led migration of legacy modules to TypeScript, delivered 14 features ahead of schedule and mentored 4 junior engineers.\n- Built Git based review workflows and release checklists that shortened code review turnaround from 3 days to 8 hours.\nProjects\n- Developed SkillForge AI, an ATS scoring platform that analyzed 3000 resumes and improved interview shortlist rates by 27%.\n- Created a WhatsApp campaign system that delivered 50000 messages with 96% delivery success for marketing teams.\n- Integrated payment, email and analytics services into a SaaS product serving 8000 monthly active users.\nSkills\nReact, Node.js, TypeScript, Next.js, PostgreSQL, MongoDB, REST APIs, GraphQL, Docker, AWS, Git, CI/CD\nEducation\nB.Tech in Artificial Intelligence and Machine Learning, GGSIPU, CGPA 9.05\n",
  "synonym": "Saiyam Rajput\nsaiyamrajput71@gmail.com | +91 98765 43210 | linkedin.com/in/saiyam-rajput | github.com/Rajputsaiyam\nProfessional Summary\nFull-stack developer who built production web platforms for startups and shipped AI features used by real customers across India.\nExperience\n- Architected a ReactJS and Node CRM dashboard with TS that reduced manual lead follow-up time by 42% for 12000 users.\n- Engineered RESTful APIs and Graph QL endpoints with Postgres and Mongo, cutting average API latency from 480ms to 190ms.\n- Deployed Docker services on Amazon Web Services with CI CD pipelines and automated rollback checks, reducing release failures by 35%.\n- Implemented NextJS server rendering and state-management improvements that increased conversion by 18% across 25000 sessions.\n- Designed micro-services for notifications and billing, improving systems design reliability to 99.9% uptime over 6 months.\n- Automated unit tests with Jest and integration checks, raising coverage to 87% and reducing production defects by 31%.\n- Optimized database queries and caching layers, decreasing dashboard load time by 55% for enterprise client teams.\n- Led migration of legacy modules to TS, delivered 14 features ahead of schedule and mentored 4 junior engineers.\n- Built Git based review workflows and release checklists that shortened code review turnaround from 3 days to 8 hours.\nProjects\n- Developed SkillForge AI, an ATS scoring platform that analyzed 3000 resumes and improved interview shortlist rates by 27%.\n- Created a WhatsApp campaign system that delivered 50000 messages with 96% delivery success for marketing teams.\n- Integrated payment, email and analytics services into a SaaS product serving 8000 monthly active users.\nSkills\nReact, Node.js, TS, NextJS, Postgres, Mongo, RESTful APIs, Graph QL, Docker, Amazon Web Services, Git, CI CD\nEducation\nB.Tech in Artificial Intelligence and Machine Learning, GGSIPU, CGPA 9.05\n",
  "weak": "John Doe\njohn@example.com\nSummary\nI am a hard worker and team player looking for a job. I worked on some websites and helped with coding tasks. Responsible for making pages and fixing bugs sometimes.\nEducation\nBachelor degree from a college.\n",
  "empty": "",
  "stuffed": "Fake Candidate\nfake@example.com | +91 98765 43210 | linkedin.com/in/fake | github.com/fake\nProfessional Summary\nlorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt\nExperience\nReact Node.js TypeScript Next.js PostgreSQL MongoDB REST APIs GraphQL Docker AWS Git State Management CI/CD System Design Microservices Unit Testing\nReact Node.js TypeScript Next.js PostgreSQL MongoDB REST APIs GraphQL Docker AWS Git State Management CI/CD System Design Microservices Unit Testing\nArchitected Engineered Developed Deployed Implemented Optimized Automated Led Built Designed Created Delivered Improved Increased Reduced Scaled\n10% 20% 30% 40% 50% 60% $5000 $9000 10000 users 20000 users 100ms 200ms 3x 5x 99%\nSkills\nReact, Node.js, TypeScript, Next.js, PostgreSQL, MongoDB, REST APIs, GraphQL, Docker, AWS, Git, State Management, CI/CD, System Design, Microservices, Unit Testing\nProjects\nReact Node.js TypeScript Next.js PostgreSQL MongoDB REST APIs GraphQL Docker AWS Git CI/CD\nEducation\nB.Tech Computer Science\n"
};
const score = (name) => runNodeFallbackAtsScore(SAMPLES[name], ROLE, JD);

test('strong resume scores high', () => {
  assert.ok(score('strong').overallScore >= 85);
});

test('stuffed resume scores well below strong', () => {
  assert.ok(score('stuffed').overallScore < 70);
  assert.ok(score('stuffed').overallScore < score('strong').overallScore - 20);
});

test('synonyms score within 5 of exact keywords', () => {
  assert.ok(Math.abs(score('synonym').overallScore - score('strong').overallScore) <= 5);
});

test('empty scores near zero in every dimension', () => {
  const result = score('empty');
  assert.ok(result.overallScore <= 5);
  for (const dim of Object.values(result.dimensions)) assert.equal(dim.score, 0);
});

test('weak below strong, empty below weak', () => {
  assert.ok(score('weak').overallScore < score('strong').overallScore);
  assert.ok(score('empty').overallScore < score('weak').overallScore);
});

test('Indian and international phones detected', () => {
  for (const phone of ['+91 98765 43210', '+91-98765-43210', '+919876543210',
    '98765 43210', '9876543210', '+1 555 123 4567']) {
    const text = `Asha Rao\nasha@example.com | ${phone}\nExperience\nBuilt web apps for clients.`;
    const result = runNodeFallbackAtsScore(text, ROLE);
    assert.ok(!result.criticalFixes.some((f) => f.includes('phone')), phone);
  }
});

test('dates and metrics are not phones', () => {
  const text = 'Asha Rao\nasha@example.com\nExperience\nWorked 2020-2024, improved speed 50% for 10000 users.';
  const result = runNodeFallbackAtsScore(text, ROLE);
  assert.ok(result.criticalFixes.some((f) => f.includes('phone')));
});

test('section words in a sentence do not count as headings', () => {
  const text = 'Asha Rao\nasha@example.com\n'
    + 'My experience and education and projects and skills and summary are all great.\n'
    + 'Built React applications for paying customers over several years.';
  const result = runNodeFallbackAtsScore(text, ROLE);
  assert.ok(result.criticalFixes.some((f) => f.includes('0/5')));
});

test('alias matching for frontend role', () => {
  const text = 'Asha Rao\nasha@example.com | +91 98765 43210\nExperience\n'
    + '- Built JS and TS interfaces with ReactJS, NextJS, Tailwind, HTML and CSS for 5000 users, improving a11y scores by 30%.\n'
    + '- Engineered RESTful APIs and Graph QL clients with Jest unit tests for production releases.';
  const { matchedKeywords } = runNodeFallbackAtsScore(text, 'Frontend Developer');
  for (const kw of ['JavaScript', 'TypeScript', 'React', 'Next.js', 'Tailwind CSS',
    'HTML5', 'CSS3', 'Accessibility (a11y)', 'REST APIs', 'GraphQL']) {
    assert.ok(matchedKeywords.includes(kw), kw);
  }
});

test('bare metric list gets little impact credit', () => {
  const text = 'Asha Rao\nasha@example.com\nExperience\n10% 20% 30% 40% $5000 10000 users 200ms 3x';
  const result = runNodeFallbackAtsScore(text, ROLE);
  assert.ok(result.dimensions.quantifiedImpact.score < 40);
  assert.ok(result.antiGaming.bareListMetrics > 0);
});

// --- Phase 2: JD must-have vs preferred matching (mirrors Python tests) ---
const { extractJdSkills } = require('../services/atsScorerService');
const JD2 = "Senior Full Stack Developer\nRequirements:\n- React\n- Node.js\n- PostgreSQL\n- Docker\nNice to have:\n- GraphQL\n- Kubernetes\n";
const RESUME_A = "Asha Rao\nasha@example.com | +91 98765 43210 | github.com/asha\nProfessional Summary\nFull-stack developer who built production web platforms for startups and shipped features used by real customers across India.\nExperience\n- Architected a React and Node.js CRM dashboard that reduced manual lead follow-up time by 42% for 12000 users.\n- Engineered PostgreSQL schemas and Docker deployments, cutting release failures by 35% across production services.\n- Optimized database queries and caching layers, decreasing dashboard load time by 55% for enterprise client teams.\n- Led migration of legacy modules, delivered 14 features ahead of schedule and mentored 4 junior engineers.\nProjects\n- Developed an analytics platform that analyzed 3000 reports and improved shortlist rates by 27% for hiring teams.\n- Created a messaging system that delivered 50000 messages with 96% delivery success for marketing teams.\nEducation\nB.Tech Computer Science\n"; // all must-haves demonstrated, no preferred
const RESUME_B = "Asha Rao\nasha@example.com | +91 98765 43210 | github.com/asha\nProfessional Summary\nFull-stack developer who built production web platforms for startups and shipped features used by real customers across India.\nExperience\n- Architected a React and Node.js CRM dashboard that reduced manual lead follow-up time by 42% for 12000 users.\n- Engineered GraphQL endpoints and Kubernetes deployments, cutting release failures by 35% across production services.\n- Optimized database queries and caching layers, decreasing dashboard load time by 55% for enterprise client teams.\n- Led migration of legacy modules, delivered 14 features ahead of schedule and mentored 4 junior engineers.\nProjects\n- Developed an analytics platform that analyzed 3000 reports and improved shortlist rates by 27% for hiring teams.\n- Created a messaging system that delivered 50000 messages with 96% delivery success for marketing teams.\nEducation\nB.Tech Computer Science\n"; // missing 2 of 4 must-haves, both preferred
const RESUME_C = "Asha Rao\nasha@example.com | +91 98765 43210 | github.com/asha\nProfessional Summary\nFull-stack developer who built production web platforms for startups and shipped features used by real customers across India.\nExperience\n- Architected a GraphQL gateway and Kubernetes platform that reduced manual follow-up time by 42% for 12000 users.\n- Engineered internal tooling and deployment automation, cutting release failures by 35% across production services.\n- Optimized database queries and caching layers, decreasing dashboard load time by 55% for enterprise client teams.\n- Led migration of legacy modules, delivered 14 features ahead of schedule and mentored 4 junior engineers.\nProjects\n- Developed an analytics platform that analyzed 3000 reports and improved shortlist rates by 27% for hiring teams.\n- Created a messaging system that delivered 50000 messages with 96% delivery success for marketing teams.\nEducation\nB.Tech Computer Science\n"; // preferred only, no must-haves
const RESUME_NINE = "Asha Rao\nasha@example.com | +91 98765 43210 | github.com/asha\nProfessional Summary\nFull-stack developer who built production web platforms for startups and shipped features used by real customers across India.\nExperience\n- Architected a React and Node.js platform with TypeScript that reduced follow-up time by 42% for 12000 users.\n- Engineered PostgreSQL and MongoDB data layers with Redis caching, cutting latency by 35% across services.\n- Deployed Docker services on AWS with GraphQL endpoints, reducing release failures by 31% for clients.\n- Optimized database queries and caching layers, decreasing dashboard load time by 55% for enterprise client teams.\n- Led migration of legacy modules, delivered 14 features ahead of schedule and mentored 4 junior engineers.\nProjects\n- Developed an analytics platform that analyzed 3000 reports and improved shortlist rates by 27% for hiring teams.\n- Created a messaging system that delivered 50000 messages with 96% delivery success for marketing teams.\nEducation\nB.Tech Computer Science\n"; // 9 of 10 must-haves
const relevance = (r) => r.dimensions.roleRelevance.score;

test('JD sections classification and jdMatch output', () => {
  const result = runNodeFallbackAtsScore(RESUME_A, ROLE, JD2);
  const jd = result.jdMatch;
  assert.deepEqual(jd.mustHave, ['React', 'Node.js', 'PostgreSQL', 'Docker']);
  assert.deepEqual(jd.preferred, ['GraphQL', 'Kubernetes']);
  assert.deepEqual(jd.matchedMustHave, jd.mustHave);
  assert.deepEqual(jd.missingMustHave, []);
  assert.deepEqual(jd.missingPreferred, ['GraphQL', 'Kubernetes']);
  assert.equal(jd.mustHaveCoverage, 100);
  assert.equal(jd.preferredCoverage, 0);
  assert.equal(jd.perSkillCredit.React, 1.0);
  assert.equal(jd.classificationSource, 'explicit-cues');
});

test('all must, no preferred scores high; missing preferred not tanked', () => {
  assert.equal(relevance(runNodeFallbackAtsScore(RESUME_A, ROLE, JD2)), 70);
});

test('missing half of must-haves capped materially lower', () => {
  const result = runNodeFallbackAtsScore(RESUME_B, ROLE, JD2);
  assert.deepEqual(result.jdMatch.missingMustHave, ['PostgreSQL', 'Docker']);
  assert.equal(result.jdMatch.mustHaveCoverage, 50);
  assert.equal(relevance(result), 45); // raw 65, capped
  assert.ok(relevance(result) < relevance(runNodeFallbackAtsScore(RESUME_A, ROLE, JD2)) - 20);
  assert.ok(result.criticalFixes.some((f) => f.includes('PostgreSQL') && f.includes('Docker')));
});

test('preferred only scores below must only', () => {
  assert.equal(relevance(runNodeFallbackAtsScore(RESUME_C, ROLE, JD2)), 30);
  assert.ok(relevance(runNodeFallbackAtsScore(RESUME_C, ROLE, JD2))
    < relevance(runNodeFallbackAtsScore(RESUME_A, ROLE, JD2)));
});

test('inline Required/Bonus parsing', () => {
  let jd = extractJdSkills('Required: React, Node.js\nBonus: GraphQL');
  assert.deepEqual(jd.mustHave, ['React', 'Node.js']);
  assert.deepEqual(jd.preferred, ['GraphQL']);
  jd = extractJdSkills('GraphQL is a plus. React experience is required.');
  assert.deepEqual(jd.mustHave, ['React']);
  assert.deepEqual(jd.preferred, ['GraphQL']);
  jd = extractJdSkills('Strong experience in Python and FastAPI. Familiarity with Docker is desirable.');
  assert.deepEqual(jd.mustHave, ['Python', 'FastAPI']);
  assert.deepEqual(jd.preferred, ['Docker']);
});

test('must-have wins when skill in both', () => {
  const jd = extractJdSkills('Required: React\nNice to have: React, GraphQL');
  assert.deepEqual(jd.mustHave, ['React']);
  assert.deepEqual(jd.preferred, ['GraphQL']);
});

test('no-cue JD treats skills as must weighted by frequency', () => {
  const jd = extractJdSkills('We build with React and Node.js. React React React everywhere. Docker helps.');
  assert.equal(jd.classificationSource, 'mention-frequency');
  assert.deepEqual(jd.mustHave, ['React', 'Node.js', 'Docker']);
  assert.deepEqual(jd.preferred, []);
  assert.ok(jd.weights.React > jd.weights['Node.js']);
});

test('JD alias extraction matches resume canonical', () => {
  const result = runNodeFallbackAtsScore(RESUME_A, ROLE,
    'Required: ReactJS, Postgres\nNice to have: Graph QL');
  assert.deepEqual(result.jdMatch.mustHave, ['React', 'PostgreSQL']);
  assert.deepEqual(result.jdMatch.matchedMustHave, ['React', 'PostgreSQL']);
  assert.equal(result.jdMatch.mustHaveCoverage, 100);
});

test('missing one of ten must-haves prevents perfect relevance', () => {
  const jdText = 'Requirements:\n- React\n- Node.js\n- TypeScript\n- PostgreSQL\n'
    + '- MongoDB\n- Docker\n- AWS\n- GraphQL\n- Redis\n- Kubernetes\n';
  const result = runNodeFallbackAtsScore(RESUME_NINE, ROLE, jdText);
  assert.deepEqual(result.jdMatch.missingMustHave, ['Kubernetes']);
  assert.equal(result.jdMatch.mustHaveCoverage, 90);
  assert.equal(relevance(result), 85); // cap curve at 90% coverage
  assert.ok(relevance(result) < 100);
});

test('list-only JD skills get partial credit', () => {
  const text = 'Asha Rao\nasha@example.com\nSkills\nReact, Node.js, PostgreSQL, Docker\n'
    + 'Experience\nBuilt internal tools for operations teams over several years.';
  const result = runNodeFallbackAtsScore(text, ROLE, JD2);
  assert.equal(result.jdMatch.mustHaveCoverage, 40);
  assert.equal(result.jdMatch.perSkillCredit.React, 0.4);
  assert.ok(relevance(result) < 45);
});

test('no-JD regression: Phase 1 probes unchanged', () => {
  assert.equal(runNodeFallbackAtsScore(SAMPLES.strong, ROLE).overallScore, 97);
  assert.equal(runNodeFallbackAtsScore(SAMPLES.stuffed, ROLE).overallScore, 44);
  assert.equal(runNodeFallbackAtsScore(SAMPLES.empty, ROLE).overallScore, 0);
  const jd = runNodeFallbackAtsScore(SAMPLES.strong, ROLE).jdMatch;
  assert.deepEqual(jd.mustHave, []);
  assert.equal(jd.mustHaveCoverage, null);
  assert.equal(jd.classificationSource, 'none');
});

test('JD without extractable skills falls back to taxonomy', () => {
  const jdText = 'We need a great teammate who communicates clearly and ships on time.';
  const withJd = runNodeFallbackAtsScore(SAMPLES.strong, ROLE, jdText);
  const without = runNodeFallbackAtsScore(SAMPLES.strong, ROLE);
  assert.equal(withJd.jdMatch.classificationSource, 'none');
  assert.equal(relevance(withJd), relevance(without));
  assert.equal(withJd.overallScore, without.overallScore);
});
