"""Phase 1 ATS accuracy tests (stdlib unittest, no torch / Sentence-BERT needed).

Run: python3 -m unittest discover -s ml-service/tests -v
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ats_scorer import ats_engine  # noqa: E402

ROLE = 'Full Stack Developer'
JD = 'Full stack developer with React, Node.js, TypeScript, PostgreSQL, REST APIs, Docker, AWS and CI/CD experience.'
SAMPLES = {'strong': 'Saiyam Rajput\nsaiyamrajput71@gmail.com | +91 98765 43210 | linkedin.com/in/saiyam-rajput | github.com/Rajputsaiyam\nProfessional Summary\nFull-stack developer who built production web platforms for startups and shipped AI features used by real customers across India.\nExperience\n- Architected a React and Node.js CRM dashboard with TypeScript that reduced manual lead follow-up time by 42% for 12000 users.\n- Engineered REST APIs and GraphQL endpoints with PostgreSQL and MongoDB, cutting average API latency from 480ms to 190ms.\n- Deployed Docker services on AWS with CI/CD pipelines and automated rollback checks, reducing release failures by 35%.\n- Implemented Next.js server rendering and state management improvements that increased conversion by 18% across 25000 sessions.\n- Designed microservices for notifications and billing, improving system design reliability to 99.9% uptime over 6 months.\n- Automated unit testing with Jest and integration checks, raising coverage to 87% and reducing production defects by 31%.\n- Optimized database queries and caching layers, decreasing dashboard load time by 55% for enterprise client teams.\n- Led migration of legacy modules to TypeScript, delivered 14 features ahead of schedule and mentored 4 junior engineers.\n- Built Git based review workflows and release checklists that shortened code review turnaround from 3 days to 8 hours.\nProjects\n- Developed SkillForge AI, an ATS scoring platform that analyzed 3000 resumes and improved interview shortlist rates by 27%.\n- Created a WhatsApp campaign system that delivered 50000 messages with 96% delivery success for marketing teams.\n- Integrated payment, email and analytics services into a SaaS product serving 8000 monthly active users.\nSkills\nReact, Node.js, TypeScript, Next.js, PostgreSQL, MongoDB, REST APIs, GraphQL, Docker, AWS, Git, CI/CD\nEducation\nB.Tech in Artificial Intelligence and Machine Learning, GGSIPU, CGPA 9.05\n', 'synonym': 'Saiyam Rajput\nsaiyamrajput71@gmail.com | +91 98765 43210 | linkedin.com/in/saiyam-rajput | github.com/Rajputsaiyam\nProfessional Summary\nFull-stack developer who built production web platforms for startups and shipped AI features used by real customers across India.\nExperience\n- Architected a ReactJS and Node CRM dashboard with TS that reduced manual lead follow-up time by 42% for 12000 users.\n- Engineered RESTful APIs and Graph QL endpoints with Postgres and Mongo, cutting average API latency from 480ms to 190ms.\n- Deployed Docker services on Amazon Web Services with CI CD pipelines and automated rollback checks, reducing release failures by 35%.\n- Implemented NextJS server rendering and state-management improvements that increased conversion by 18% across 25000 sessions.\n- Designed micro-services for notifications and billing, improving systems design reliability to 99.9% uptime over 6 months.\n- Automated unit tests with Jest and integration checks, raising coverage to 87% and reducing production defects by 31%.\n- Optimized database queries and caching layers, decreasing dashboard load time by 55% for enterprise client teams.\n- Led migration of legacy modules to TS, delivered 14 features ahead of schedule and mentored 4 junior engineers.\n- Built Git based review workflows and release checklists that shortened code review turnaround from 3 days to 8 hours.\nProjects\n- Developed SkillForge AI, an ATS scoring platform that analyzed 3000 resumes and improved interview shortlist rates by 27%.\n- Created a WhatsApp campaign system that delivered 50000 messages with 96% delivery success for marketing teams.\n- Integrated payment, email and analytics services into a SaaS product serving 8000 monthly active users.\nSkills\nReact, Node.js, TS, NextJS, Postgres, Mongo, RESTful APIs, Graph QL, Docker, Amazon Web Services, Git, CI CD\nEducation\nB.Tech in Artificial Intelligence and Machine Learning, GGSIPU, CGPA 9.05\n', 'weak': 'John Doe\njohn@example.com\nSummary\nI am a hard worker and team player looking for a job. I worked on some websites and helped with coding tasks. Responsible for making pages and fixing bugs sometimes.\nEducation\nBachelor degree from a college.\n', 'empty': '', 'stuffed': 'Fake Candidate\nfake@example.com | +91 98765 43210 | linkedin.com/in/fake | github.com/fake\nProfessional Summary\nlorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt\nExperience\nReact Node.js TypeScript Next.js PostgreSQL MongoDB REST APIs GraphQL Docker AWS Git State Management CI/CD System Design Microservices Unit Testing\nReact Node.js TypeScript Next.js PostgreSQL MongoDB REST APIs GraphQL Docker AWS Git State Management CI/CD System Design Microservices Unit Testing\nArchitected Engineered Developed Deployed Implemented Optimized Automated Led Built Designed Created Delivered Improved Increased Reduced Scaled\n10% 20% 30% 40% 50% 60% $5000 $9000 10000 users 20000 users 100ms 200ms 3x 5x 99%\nSkills\nReact, Node.js, TypeScript, Next.js, PostgreSQL, MongoDB, REST APIs, GraphQL, Docker, AWS, Git, State Management, CI/CD, System Design, Microservices, Unit Testing\nProjects\nReact Node.js TypeScript Next.js PostgreSQL MongoDB REST APIs GraphQL Docker AWS Git CI/CD\nEducation\nB.Tech Computer Science\n'}


def score(name):
    return ats_engine.evaluate(SAMPLES[name], ROLE, JD)


class TestPhase1Accuracy(unittest.TestCase):
    def test_strong_resume_scores_high(self):
        self.assertGreaterEqual(score("strong")["overallScore"], 85)

    def test_stuffed_resume_scores_well_below_strong(self):
        self.assertLess(score("stuffed")["overallScore"], 70)
        self.assertLess(score("stuffed")["overallScore"], score("strong")["overallScore"] - 20)

    def test_synonyms_score_within_5_of_exact_keywords(self):
        self.assertLessEqual(
            abs(score("synonym")["overallScore"] - score("strong")["overallScore"]), 5)

    def test_empty_scores_near_zero(self):
        result = score("empty")
        self.assertLessEqual(result["overallScore"], 5)
        for dim in result["dimensions"].values():
            self.assertEqual(dim["score"], 0)

    def test_weak_below_strong_and_empty_below_weak(self):
        self.assertLess(score("weak")["overallScore"], score("strong")["overallScore"])
        self.assertLess(score("empty")["overallScore"], score("weak")["overallScore"])

    def test_indian_and_international_phones_detected(self):
        for phone in ["+91 98765 43210", "+91-98765-43210", "+919876543210",
                      "98765 43210", "9876543210", "+1 555 123 4567"]:
            text = "Asha Rao\nasha@example.com | " + phone + "\nExperience\nBuilt web apps for clients."
            details = ats_engine.evaluate(text, ROLE)["dimensions"]["parseability"]["details"]
            self.assertTrue(details["has_phone"], phone)

    def test_dates_and_metrics_are_not_phones(self):
        text = "Asha Rao\nasha@example.com\nExperience\nWorked 2020-2024, improved speed 50% for 10000 users."
        details = ats_engine.evaluate(text, ROLE)["dimensions"]["parseability"]["details"]
        self.assertFalse(details["has_phone"])

    def test_section_words_in_sentence_do_not_count_as_headings(self):
        text = ("Asha Rao\nasha@example.com\n"
                "My experience and education and projects and skills and summary are all great.\n"
                "Built React applications for paying customers over several years.")
        details = ats_engine.evaluate(text, ROLE)["dimensions"]["parseability"]["details"]
        self.assertEqual(details["sections_found_count"], 0)

    def test_alias_matching_frontend(self):
        text = ("Asha Rao\nasha@example.com | +91 98765 43210\nExperience\n"
                "- Built JS and TS interfaces with ReactJS, NextJS, Tailwind, HTML and CSS for 5000 users, "
                "improving a11y scores by 30%.\n"
                "- Engineered RESTful APIs and Graph QL clients with Jest unit tests for production releases.")
        result = ats_engine.evaluate(text, "Frontend Developer")
        matched = result["matchedKeywords"]
        for kw in ["JavaScript", "TypeScript", "React", "Next.js", "Tailwind CSS",
                   "HTML5", "CSS3", "Accessibility (a11y)", "REST APIs", "GraphQL"]:
            self.assertIn(kw, matched)

    def test_bare_metric_list_gets_little_impact_credit(self):
        text = "Asha Rao\nasha@example.com\nExperience\n10% 20% 30% 40% $5000 10000 users 200ms 3x"
        dim = ats_engine.evaluate(text, ROLE)["dimensions"]["quantifiedImpact"]
        self.assertLess(dim["score"], 40)
        self.assertGreater(dim["details"]["bare_list_metrics"], 0)


# --- Phase 2: JD must-have vs preferred matching ---
from ats_scorer import extract_jd_skills  # noqa: E402

JD2 = "Senior Full Stack Developer\nRequirements:\n- React\n- Node.js\n- PostgreSQL\n- Docker\nNice to have:\n- GraphQL\n- Kubernetes\n"
RESUME_A = "Asha Rao\nasha@example.com | +91 98765 43210 | github.com/asha\nProfessional Summary\nFull-stack developer who built production web platforms for startups and shipped features used by real customers across India.\nExperience\n- Architected a React and Node.js CRM dashboard that reduced manual lead follow-up time by 42% for 12000 users.\n- Engineered PostgreSQL schemas and Docker deployments, cutting release failures by 35% across production services.\n- Optimized database queries and caching layers, decreasing dashboard load time by 55% for enterprise client teams.\n- Led migration of legacy modules, delivered 14 features ahead of schedule and mentored 4 junior engineers.\nProjects\n- Developed an analytics platform that analyzed 3000 reports and improved shortlist rates by 27% for hiring teams.\n- Created a messaging system that delivered 50000 messages with 96% delivery success for marketing teams.\nEducation\nB.Tech Computer Science\n"  # all must-haves demonstrated, no preferred
RESUME_B = "Asha Rao\nasha@example.com | +91 98765 43210 | github.com/asha\nProfessional Summary\nFull-stack developer who built production web platforms for startups and shipped features used by real customers across India.\nExperience\n- Architected a React and Node.js CRM dashboard that reduced manual lead follow-up time by 42% for 12000 users.\n- Engineered GraphQL endpoints and Kubernetes deployments, cutting release failures by 35% across production services.\n- Optimized database queries and caching layers, decreasing dashboard load time by 55% for enterprise client teams.\n- Led migration of legacy modules, delivered 14 features ahead of schedule and mentored 4 junior engineers.\nProjects\n- Developed an analytics platform that analyzed 3000 reports and improved shortlist rates by 27% for hiring teams.\n- Created a messaging system that delivered 50000 messages with 96% delivery success for marketing teams.\nEducation\nB.Tech Computer Science\n"  # missing 2 of 4 must-haves, both preferred
RESUME_C = "Asha Rao\nasha@example.com | +91 98765 43210 | github.com/asha\nProfessional Summary\nFull-stack developer who built production web platforms for startups and shipped features used by real customers across India.\nExperience\n- Architected a GraphQL gateway and Kubernetes platform that reduced manual follow-up time by 42% for 12000 users.\n- Engineered internal tooling and deployment automation, cutting release failures by 35% across production services.\n- Optimized database queries and caching layers, decreasing dashboard load time by 55% for enterprise client teams.\n- Led migration of legacy modules, delivered 14 features ahead of schedule and mentored 4 junior engineers.\nProjects\n- Developed an analytics platform that analyzed 3000 reports and improved shortlist rates by 27% for hiring teams.\n- Created a messaging system that delivered 50000 messages with 96% delivery success for marketing teams.\nEducation\nB.Tech Computer Science\n"  # preferred only, no must-haves
RESUME_NINE = "Asha Rao\nasha@example.com | +91 98765 43210 | github.com/asha\nProfessional Summary\nFull-stack developer who built production web platforms for startups and shipped features used by real customers across India.\nExperience\n- Architected a React and Node.js platform with TypeScript that reduced follow-up time by 42% for 12000 users.\n- Engineered PostgreSQL and MongoDB data layers with Redis caching, cutting latency by 35% across services.\n- Deployed Docker services on AWS with GraphQL endpoints, reducing release failures by 31% for clients.\n- Optimized database queries and caching layers, decreasing dashboard load time by 55% for enterprise client teams.\n- Led migration of legacy modules, delivered 14 features ahead of schedule and mentored 4 junior engineers.\nProjects\n- Developed an analytics platform that analyzed 3000 reports and improved shortlist rates by 27% for hiring teams.\n- Created a messaging system that delivered 50000 messages with 96% delivery success for marketing teams.\nEducation\nB.Tech Computer Science\n"  # 9 of 10 must-haves


def relevance(result):
    return result["dimensions"]["roleRelevance"]["score"]


class TestPhase2JdMatching(unittest.TestCase):
    def test_sections_classification_and_jd_match_output(self):
        result = ats_engine.evaluate(RESUME_A, ROLE, JD2)
        jd = result["jdMatch"]
        self.assertEqual(jd["mustHave"], ["React", "Node.js", "PostgreSQL", "Docker"])
        self.assertEqual(jd["preferred"], ["GraphQL", "Kubernetes"])
        self.assertEqual(jd["matchedMustHave"], jd["mustHave"])
        self.assertEqual(jd["missingMustHave"], [])
        self.assertEqual(jd["missingPreferred"], ["GraphQL", "Kubernetes"])
        self.assertEqual(jd["mustHaveCoverage"], 100.0)
        self.assertEqual(jd["preferredCoverage"], 0.0)
        self.assertEqual(jd["perSkillCredit"]["React"], 1.0)
        self.assertEqual(jd["classificationSource"], "explicit-cues")

    def test_all_must_no_preferred_scores_high_missing_preferred_not_tanked(self):
        # 70% must weight earned in full; missing all preferred costs only 30.
        self.assertEqual(relevance(ats_engine.evaluate(RESUME_A, ROLE, JD2)), 70)

    def test_missing_half_must_haves_capped_materially_lower(self):
        result = ats_engine.evaluate(RESUME_B, ROLE, JD2)
        self.assertEqual(result["jdMatch"]["missingMustHave"], ["PostgreSQL", "Docker"])
        self.assertEqual(result["jdMatch"]["mustHaveCoverage"], 50.0)
        self.assertEqual(relevance(result), 45)  # raw 65, capped
        self.assertLess(relevance(result), relevance(ats_engine.evaluate(RESUME_A, ROLE, JD2)) - 20)
        self.assertTrue(any("PostgreSQL" in f and "Docker" in f
                            for f in result["criticalFixes"]))

    def test_preferred_only_scores_below_must_only(self):
        self.assertEqual(relevance(ats_engine.evaluate(RESUME_C, ROLE, JD2)), 30)
        self.assertLess(relevance(ats_engine.evaluate(RESUME_C, ROLE, JD2)),
                        relevance(ats_engine.evaluate(RESUME_A, ROLE, JD2)))

    def test_inline_required_and_bonus_parsing(self):
        jd = extract_jd_skills("Required: React, Node.js\nBonus: GraphQL")
        self.assertEqual(jd["mustHave"], ["React", "Node.js"])
        self.assertEqual(jd["preferred"], ["GraphQL"])
        jd = extract_jd_skills("GraphQL is a plus. React experience is required.")
        self.assertEqual(jd["mustHave"], ["React"])
        self.assertEqual(jd["preferred"], ["GraphQL"])
        jd = extract_jd_skills(
            "Strong experience in Python and FastAPI. Familiarity with Docker is desirable.")
        self.assertEqual(jd["mustHave"], ["Python", "FastAPI"])
        self.assertEqual(jd["preferred"], ["Docker"])

    def test_must_have_wins_when_skill_in_both(self):
        jd = extract_jd_skills("Required: React\nNice to have: React, GraphQL")
        self.assertEqual(jd["mustHave"], ["React"])
        self.assertEqual(jd["preferred"], ["GraphQL"])

    def test_no_cue_jd_treats_skills_as_must_weighted_by_frequency(self):
        jd = extract_jd_skills("We build with React and Node.js. React React React everywhere. Docker helps.")
        self.assertEqual(jd["classificationSource"], "mention-frequency")
        self.assertEqual(jd["mustHave"], ["React", "Node.js", "Docker"])
        self.assertEqual(jd["preferred"], [])
        self.assertGreater(jd["weights"]["React"], jd["weights"]["Node.js"])

    def test_jd_alias_extraction_matches_resume_canonical(self):
        jd_text = "Required: ReactJS, Postgres\nNice to have: Graph QL"
        result = ats_engine.evaluate(RESUME_A, ROLE, jd_text)
        self.assertEqual(result["jdMatch"]["mustHave"], ["React", "PostgreSQL"])
        self.assertEqual(result["jdMatch"]["matchedMustHave"], ["React", "PostgreSQL"])
        self.assertEqual(result["jdMatch"]["mustHaveCoverage"], 100.0)

    def test_missing_one_of_ten_must_haves_prevents_perfect_relevance(self):
        jd_text = ("Requirements:\n- React\n- Node.js\n- TypeScript\n- PostgreSQL\n"
                   "- MongoDB\n- Docker\n- AWS\n- GraphQL\n- Redis\n- Kubernetes\n")
        result = ats_engine.evaluate(RESUME_NINE, ROLE, jd_text)
        self.assertEqual(result["jdMatch"]["missingMustHave"], ["Kubernetes"])
        self.assertEqual(result["jdMatch"]["mustHaveCoverage"], 90.0)
        self.assertEqual(relevance(result), 85)  # cap curve at 90% coverage
        self.assertLess(relevance(result), 100)

    def test_list_only_jd_skills_get_partial_credit(self):
        text = ("Asha Rao\nasha@example.com\nSkills\nReact, Node.js, PostgreSQL, Docker\n"
                "Experience\nBuilt internal tools for operations teams over several years.")
        result = ats_engine.evaluate(text, ROLE, JD2)
        self.assertEqual(result["jdMatch"]["mustHaveCoverage"], 40.0)
        self.assertEqual(result["jdMatch"]["perSkillCredit"]["React"], 0.4)
        self.assertLess(relevance(result), 45)

    def test_no_jd_regression_phase1_probes_unchanged(self):
        self.assertEqual(ats_engine.evaluate(SAMPLES["strong"], ROLE)["overallScore"], 97)
        self.assertEqual(ats_engine.evaluate(SAMPLES["stuffed"], ROLE)["overallScore"], 44)
        self.assertEqual(ats_engine.evaluate(SAMPLES["empty"], ROLE)["overallScore"], 0)
        jd = ats_engine.evaluate(SAMPLES["strong"], ROLE)["jdMatch"]
        self.assertEqual(jd["mustHave"], [])
        self.assertIsNone(jd["mustHaveCoverage"])
        self.assertEqual(jd["classificationSource"], "none")

    def test_jd_without_extractable_skills_falls_back_to_taxonomy(self):
        jd_text = "We need a great teammate who communicates clearly and ships on time."
        with_jd = ats_engine.evaluate(SAMPLES["strong"], ROLE, jd_text)
        without = ats_engine.evaluate(SAMPLES["strong"], ROLE)
        self.assertEqual(with_jd["jdMatch"]["classificationSource"], "none")
        self.assertEqual(relevance(with_jd), relevance(without))
        self.assertEqual(with_jd["overallScore"], without["overallScore"])


if __name__ == "__main__":
    unittest.main()
