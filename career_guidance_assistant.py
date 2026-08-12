"""
AI Career Guidance Assistant - Career Chatbot
Free Online AI & Data Science Internship Task AI-SS-005

Covers every Learning Objective from the task brief:
  - NLP Fundamentals (preprocessing, tokenization, intent recognition) -> preprocess_text(), classify_intent()
  - Career Domain Knowledge                                             -> load_career_data()
  - Intent Classification                                               -> classify_intent()
  - Profile-Based Recommendations                                       -> recommend_careers() (NEW - actually
                                                                            uses self.user_profile, unlike the
                                                                            original which returned every career
                                                                            regardless of what the user said)
  - Dialog Management                                                   -> self.state in handle()
  - Knowledge Base Integration                                          -> career_data dict, connected via handle()

Also implements "Skill Requirement Analysis" (a required Core Feature):
  compare_skills() shows what skills a user already has vs. what's missing
  for a target career.

Fixes vs. the original sample:
  - self.user_profile was defined but never actually populated or used -
    recommendations were identical for every user. Now the assistant asks
    for skills/interests and uses them to rank and filter recommendations.
  - Removed nltk.download() calls - uses a built-in stopword list instead,
    so the script runs immediately with no internet dependency.

No external database required - Python dictionaries only, per the task's
own guidance.
"""

import re
import random
import warnings
warnings.filterwarnings('ignore')

STOPWORDS = set("""
a an the and or but if while is are was were be been being to of in on
for with at by from as this that these those it its it's i you he she
they we our your their his her them us do does did doing have has had
having not no nor so than too very can will just should now
""".split())


class CareerGuidanceAssistant:
    def __init__(self):
        self.intents = self.load_intents()
        self.career_data = self.load_career_data()
        self.user_profile = {'skills': [], 'interests': []}
        self.state = "greeting"  # dialog management

    # ------------------------------------------------------------------
    # Intents
    # ------------------------------------------------------------------
    def load_intents(self):
        return {
            'greeting': ['hi', 'hello', 'hey', 'good morning', 'hi there'],
            'career_paths': ['career', 'path', 'job', 'profession', 'options'],
            'skills_input': ['my skills', "i know", "i can", 'proficient in', 'skilled in'],
            'interests_input': ['i like', 'i enjoy', 'passionate about', 'interested in'],
            'recommend': ['recommend', 'suggest', 'advise', 'guide'],
            'skill_gap': ['what skills', 'skills needed', 'skills required', 'skill gap'],
            'salary': ['salary', 'pay', 'compensation', 'earn'],
            'trends': ['trend', 'future', 'demand', 'growing'],
            'thank_you': ['thank', 'thanks', 'appreciate'],
            'bye': ['quit', 'exit', 'bye', 'goodbye'],
        }

    def preprocess_text(self, text):
        cleaned = text.lower()
        cleaned = re.sub(r'[^a-zA-Z\s]', '', cleaned)
        tokens = cleaned.split()
        tokens = [t for t in tokens if t not in STOPWORDS]
        return tokens

    def classify_intent(self, text):
        text_lower = text.lower()
        for intent, patterns in self.intents.items():
            for pattern in patterns:
                # Match only at a word START boundary (not a full word-boundary
                # on both sides). A leading \b avoids "hi" false-matching inside
                # "machine" (mac-HI-ne, no boundary before "hi" there), while
                # still letting "trend" match "trends" (plural), which a
                # trailing \b would block.
                if re.search(r'\b' + re.escape(pattern), text_lower):
                    return intent
        return 'unknown'

    # ------------------------------------------------------------------
    # Career knowledge base
    # ------------------------------------------------------------------
    def load_career_data(self):
        return {
            'AI/ML Engineer': {
                'description': "Design and implement machine learning models and AI solutions for various applications.",
                'skills': ['python', 'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'statistics'],
                'salary_range': 'Rs 8-25 LPA', 'demand': 'High',
                'industries': ['Technology', 'Healthcare', 'Finance', 'Automotive'], 'growth': '30%+ Yearly'
            },
            'Data Scientist': {
                'description': "Analyze complex data sets to uncover insights and drive business decisions.",
                'skills': ['python', 'r', 'statistics', 'sql', 'data visualization', 'machine learning'],
                'salary_range': 'Rs 10-30 LPA', 'demand': 'Very High',
                'industries': ['Technology', 'Finance', 'Healthcare', 'E-Commerce'], 'growth': '25%+ Yearly'
            },
            'Software Engineer': {
                'description': "Design, develop, and maintain software applications and systems.",
                'skills': ['java', 'python', 'c++', 'data structures', 'algorithms', 'sql'],
                'salary_range': 'Rs 6-20 LPA', 'demand': 'High',
                'industries': ['Technology', 'Finance', 'Healthcare', 'Gaming'], 'growth': '15%+ Yearly'
            },
            'Full Stack Developer': {
                'description': "Build complete web applications from frontend to backend.",
                'skills': ['javascript', 'react', 'node.js', 'python', 'sql', 'html/css'],
                'salary_range': 'Rs 8-22 LPA', 'demand': 'High',
                'industries': ['Technology', 'E-Commerce', 'EdTech', 'FinTech'], 'growth': '20%+ Yearly'
            },
            'Data Analyst': {
                'description': "Interpret data and provide actionable insights for business decisions.",
                'skills': ['sql', 'excel', 'python', 'data visualization', 'statistics'],
                'salary_range': 'Rs 5-15 LPA', 'demand': 'Very High',
                'industries': ['Finance', 'Marketing', 'Healthcare', 'Retail'], 'growth': '15%+ Yearly'
            },
            'DevOps Engineer': {
                'description': "Manage infrastructure, CI/CD pipelines, and cloud deployments.",
                'skills': ['linux', 'docker', 'kubernetes', 'aws', 'jenkins', 'python'],
                'salary_range': 'Rs 8-25 LPA', 'demand': 'High',
                'industries': ['Technology', 'Finance', 'Healthcare'], 'growth': '25%+ Yearly'
            },
            'Cyber Security Engineer': {
                'description': "Protect systems and networks from cyber threats and attacks.",
                'skills': ['network security', 'cryptography', 'python', 'linux', 'penetration testing'],
                'salary_range': 'Rs 8-30 LPA', 'demand': 'Very High',
                'industries': ['Finance', 'Government', 'Technology', 'Defense'], 'growth': '30%+ Yearly'
            },
            'Product Manager': {
                'description': "Lead product development, define requirements, and manage product lifecycle.",
                'skills': ['product strategy', 'market research', 'agile', 'communication', 'data analysis'],
                'salary_range': 'Rs 10-35 LPA', 'demand': 'High',
                'industries': ['Technology', 'E-Commerce', 'FinTech', 'Healthcare'], 'growth': '15%+ Yearly'
            }
        }

    # ------------------------------------------------------------------
    # Extract skills/interests mentioned in free text
    # ------------------------------------------------------------------
    def extract_skills_from_text(self, text):
        text_lower = text.lower()
        all_known_skills = set()
        for info in self.career_data.values():
            all_known_skills.update(info['skills'])
        # Full word-boundary match here (both sides) - skills are matched as
        # whole words/phrases, e.g. a single-letter skill like "r" must not
        # match inside unrelated words like "for" or "learning".
        found = [s for s in all_known_skills if re.search(r'\b' + re.escape(s) + r'\b', text_lower)]
        return found

    # ------------------------------------------------------------------
    # PROFILE-BASED RECOMMENDATIONS (required objective - the original
    # sample ignored user_profile entirely and returned every career).
    # ------------------------------------------------------------------
    def recommend_careers(self, top_n=3):
        user_skills = set(self.user_profile['skills'])

        if not user_skills:
            return ("I don't have any skills or interests from you yet. "
                    "Tell me what you're skilled in or interested in (e.g. "
                    "\"I know Python and SQL\" or \"I'm interested in AI\"), "
                    "and I'll match you with relevant careers.")

        scored = []
        for career, info in self.career_data.items():
            career_skills = set(info['skills'])
            overlap = user_skills & career_skills
            if overlap:
                match_pct = round(len(overlap) / len(career_skills) * 100, 1)
                scored.append((career, info, overlap, match_pct))

        if not scored:
            return ("I couldn't find a strong match for your current skills. "
                    "Try telling me more skills, or ask about a specific career path.")

        scored.sort(key=lambda x: x[3], reverse=True)
        scored = scored[:top_n]

        output = "Based on your profile, here are your best-matched career paths:\n\n"
        for career, info, overlap, match_pct in scored:
            output += f"{career} - {match_pct}% skill match\n"
            output += f"   {info['description']}\n"
            output += f"   Matching skills: {', '.join(overlap)}\n"
            output += f"   Salary: {info['salary_range']} | Demand: {info['demand']}\n\n"
        return output

    # ------------------------------------------------------------------
    # SKILL REQUIREMENT ANALYSIS (required Core Feature)
    # ------------------------------------------------------------------
    def compare_skills(self, career_name):
        # Fuzzy match career name against known careers
        match = None
        for career in self.career_data:
            if career.lower() in career_name.lower() or career_name.lower() in career.lower():
                match = career
                break
        if not match:
            return (f"I don't have data on that specific role. Available paths: "
                     f"{', '.join(self.career_data.keys())}")

        required = set(self.career_data[match]['skills'])
        have = set(self.user_profile['skills'])
        missing = required - have
        matched = required & have

        result = f"Skill analysis for {match}:\n"
        result += f"   You already have: {', '.join(matched) if matched else 'none yet'}\n"
        result += f"   Still needed: {', '.join(missing) if missing else 'nothing - you meet all listed skills!'}\n"
        return result

    # ------------------------------------------------------------------
    # Trends (kept from original, works fine)
    # ------------------------------------------------------------------
    def get_trends(self):
        return """Current Industry Trends:

1. Artificial Intelligence & Machine Learning - Growing at 30%+ yearly
2. Cloud Computing - High demand for AWS, Azure, GCP skills
3. Cyber Security - Critical need across all industries
4. Data Science & Analytics - Data-driven decision making
5. DevOps - Automation and CI/CD practices
6. Full Stack Development - Complete web applications
7. Biotechnology - AI in healthcare and research
8. Green Technology - Sustainable and renewable energy

Tip: Focus on skills that combine technology with domain expertise."""

    # ------------------------------------------------------------------
    # Dialog management: main entry point
    # ------------------------------------------------------------------
    def handle(self, user_input):
        intent = self.classify_intent(user_input)

        if intent == 'bye':
            return "Thank you for using the AI Career Guidance Assistant. Best of luck with your career journey!", True

        if intent == 'thank_you':
            return "You're welcome! Feel free to ask if you have more questions about your career.", False

        if intent == 'greeting':
            return ("Hello! Welcome to the AI Career Guidance Assistant. Tell me your skills or interests "
                    "and I'll suggest career paths, or ask about salary/trends for any role."), False

        if intent == 'skills_input' or intent == 'interests_input':
            found = self.extract_skills_from_text(user_input)
            if found:
                for s in found:
                    if s not in self.user_profile['skills']:
                        self.user_profile['skills'].append(s)
                return (f"Got it - noted: {', '.join(found)}. Want recommendations now? "
                        "Just say 'recommend'."), False
            return ("I didn't catch specific skills in that. Try naming ones like Python, SQL, "
                    "Machine Learning, or Communication."), False

        if intent == 'recommend' or intent == 'career_paths':
            return self.recommend_careers(), False

        if intent == 'skill_gap':
            # Try to find a career name mentioned in the same message first.
            for career in self.career_data:
                if career.lower() in user_input.lower():
                    return self.compare_skills(career), False
            return ("Which career are you targeting? For example: "
                     "'What skills do I need for Data Scientist?'"), False

        # If message names a specific career and mentions "skill", treat as skill-gap query
        for career in self.career_data:
            if career.lower() in user_input.lower() and 'skill' in user_input.lower():
                return self.compare_skills(career), False

        if intent == 'salary':
            return "Here are salary ranges by role:\n\n" + "\n".join(
                f"  {c}: {info['salary_range']}" for c, info in self.career_data.items()
            ), False

        if intent == 'trends':
            return self.get_trends(), False

        return "I'm not sure I understood. Could you tell me your skills, interests, or ask about a specific career?", False


# ----------------------------------------------------------------------
# Run as a console chatbot
# ----------------------------------------------------------------------
if __name__ == "__main__":
    assistant = CareerGuidanceAssistant()
    print("AI Career Guidance Assistant")
    print("=" * 60)
    print("Assistant: Hi! Tell me your skills/interests, or say 'help' style "
          "things like 'recommend', 'trends', 'salary'. Type 'bye' to exit.\n")

    while True:
        user_input = input("You: ")
        reply, should_exit = assistant.handle(user_input)
        print(f"\nAssistant: {reply}\n")
        if should_exit:
            break
