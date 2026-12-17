"""Public editorial copy. Only public commits have source URLs."""

from datetime import date
from textwrap import wrap

from github_stats import USER

PROFILE = f"https://github.com/{USER}"
TELEGRAM = "https://t.me/Flanate1"
QUIZ = "https://florate.me/codequiz/"
ROLE = "AI & Full-Stack Developer"
LOCATION = "Astana, Kazakhstan"
BIO = (
    "I build software that turns speech and video into useful records. "
    "I work on everything from speech recognition and player tracking to the "
    "interfaces people use to check the results."
)


def milestone(repo, sha, day, subject):
    d = date.fromisoformat(day)
    return {
        "repo": repo,
        "sha": sha,
        "day": day,
        "subject": subject,
        "display": d.strftime("%b %d"),
        "lines": wrap(subject, width=30),
        "url": f"{PROFILE}/{repo}/commit/{sha}",
    }


HISTORY = [
    milestone(
        "codequiz",
        "2da6662aee97462a9b1763ee07aea444a7e3c009",
        "2026-12-13",
        "Published CodeQuiz for C and C++ exam practice",
    ),
    milestone(
        "education-app",
        "4c0011b877f95748095f1f080823448959aad6b5",
        "2026-10-04",
        "Added progress tracking to a bilingual learning app",
    ),
    milestone(
        "Scout.AI",
        "8e6d26fb3ad89ebaca530d50b1992c2a1bde79db",
        "2026-10-03",
        "Released Scout.AI for football video analysis",
    ),
    milestone(
        "ai-meeting-minutes",
        "f781344ff47119ccd394d7aeb691961c414c6f9e",
        "2026-09-29",
        "Turned meeting audio into notes and action items",
    ),
    milestone(
        "Puzzle-Project-plays",
        "079267504b7fc91d4235bc6b1e7571670fcf9020",
        "2026-04-27",
        "Built a sliding tile puzzle in Java Swing",
    ),
    milestone(
        "Gym-bot-backend",
        "83d516d3f10d360afa3e3eb0dc65abb7005185b4",
        "2026-04-16",
        "Started a Telegram workout bot in Python",
    ),
]

PROJECTS = {
    "vionel": {
        "title": "Vionel",
        "lines": ("Recruiters review voice interviews", "with quotes from each transcript."),
        "stack": ("FastAPI", "Next.js", "LiveKit"),
    },
    "lifeos": {
        "title": "LifeOS",
        "lines": ("A Telegram Mini App and dashboard", "for notes, reminders and workouts."),
        "stack": ("TypeScript", "React", "PostgreSQL"),
    },
    "scout": {
        "title": "Scout.AI",
        "url": PROFILE + "/Scout.AI",
        "lines": ("Track a player in a football clip", "and map their movement on screen."),
        "stack": ("Python", "OpenCV", "React"),
    },
    "codequiz": {
        "title": "CodeQuiz",
        "url": PROFILE + "/codequiz",
        "lines": ("Practice C and C++ with flashcards,", "timed quizzes and error review."),
        "stack": ("JavaScript", "React", "Vite"),
    },
}
