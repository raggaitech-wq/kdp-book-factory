from __future__ import annotations

PROMPT_FAMILIES: dict[str, dict[str, list[str]]] = {
    "intro_instruction": {
        "welcome_message": [
            "Welcome to a journaling practice built around honesty, clarity, and calm reflection.",
            "This journal is a quiet space to notice what is true for you and write without pressure.",
            "Use these pages as a steady routine for reflection, emotional awareness, and small growth.",
            "Let this journal become a simple daily place to pause, reflect, and reset with intention.",
        ],
        "how_to_use": [
            "Choose a regular time, answer the prompts briefly, and focus on progress rather than perfection.",
            "Return to these pages consistently, even on busy days, and write whatever feels most honest.",
            "Treat each page as a gentle check-in and allow short, imperfect answers to be enough.",
            "Use the prompts as guidance, then expand freely whenever a thought feels important to explore.",
        ],
        "encouragement": [
            "You do not need the right words to begin; clarity often appears after a few honest sentences.",
            "A steady reflection habit grows through repetition, not through perfect insight on every page.",
            "Small moments of honest writing can reveal patterns that are easy to miss in a rushed day.",
            "Keep showing up with curiosity and patience, and let the practice build confidence over time.",
        ],
    },
    "values_focus": {
        "core_values": [
            "Which values feel most important to the life you want to build right now?",
            "What personal values do you want your next season of life to reflect more clearly?",
            "Which values help you feel grounded, honest, and aligned with yourself?",
            "What guiding values do you want to return to when life feels noisy or uncertain?",
        ],
        "current_focus": [
            "What deserves your energy and attention most in this season?",
            "Which part of your life needs the most intention from you right now?",
            "Where would focused effort create the most meaningful change for you at the moment?",
            "What area of life feels ready for clearer boundaries, care, or commitment?",
        ],
        "intention": [
            "What simple intention would help you move through this season with more clarity?",
            "How do you want to show up for yourself in the weeks ahead?",
            "What mindset would support the version of you that you are trying to become?",
            "What quiet promise do you want to make to yourself before you begin this practice?",
        ],
    },
    "daily_reflection": {
        "prompt_1": [
            "What felt most meaningful in your day today?",
            "What part of today deserves a second look from you?",
            "What moment from today still feels emotionally present?",
            "What stood out most clearly in your day, and why?",
            "Where did you feel most like yourself today?",
            "What experience from today left the strongest impression on you?",
        ],
        "prompt_2": [
            "What are you learning about yourself through your recent experiences?",
            "What pattern in your thoughts or actions is becoming easier to notice?",
            "What does your response to today reveal about what you need right now?",
            "How did your choices today reflect your current priorities?",
            "What reaction or habit would you like to understand more deeply?",
            "What is one truth about yourself that feels clearer today than it did before?",
        ],
        "prompt_3": [
            "What would support you best tomorrow?",
            "What small shift would make tomorrow feel more grounded or intentional?",
            "How can you care for yourself more thoughtfully in the next day?",
            "What do you want to carry forward, and what do you want to release before tomorrow?",
            "What simple action could help tomorrow feel lighter or more focused?",
            "How can tomorrow reflect what you learned today?",
        ],
        "free_write": [
            "Use this space to write freely about anything still on your mind.",
            "Write without editing and see what feels important to name more fully.",
            "Expand on any feeling, thought, or insight that needs more room on the page.",
            "Let this final space hold anything that does not fit neatly into the guided prompts.",
            "Use the rest of this page for uncensored reflection, details, or emotional processing.",
            "Keep writing here if a thought, memory, or realization wants more attention.",
        ],
    },
    "gratitude_log": {
        "gratitude_1": [
            "Name one person, moment, or detail you feel grateful for today.",
            "What is one ordinary thing from today that deserves appreciation?",
            "What simple part of life felt quietly supportive today?",
            "What experience today made your life feel a little richer or steadier?",
        ],
        "gratitude_2": [
            "What challenge helped you notice something good more clearly?",
            "What difficulty still contained a small gift, lesson, or kindness?",
            "Where did gratitude show up in an unexpected form today?",
            "What are you thankful for that you might have overlooked on a busy day?",
        ],
        "gratitude_3": [
            "What strength in yourself are you grateful to have right now?",
            "What quality in yourself deserves appreciation today?",
            "What part of your growth story are you thankful for, even if it is unfinished?",
            "What inner resource helped you meet the day in a meaningful way?",
        ],
        "reflection_note": [
            "How does gratitude change the way you see this season of your life?",
            "What becomes easier to notice when you pause long enough to feel grateful?",
            "How does naming gratitude affect your energy, perspective, or mood?",
            "What do today’s gratitude notes reveal about what matters most to you?",
        ],
    },
    "goal_clarity": {
        "priority_goal": [
            "What goal matters most to you right now?",
            "Which meaningful goal deserves your clearest attention in this season?",
            "What outcome are you most ready to commit to at this point in your life?",
            "What priority would make the biggest positive difference if you pursued it steadily?",
        ],
        "why_it_matters": [
            "Why does this goal matter to you on a personal level?",
            "What makes this goal emotionally important, not just practically useful?",
            "How would progress on this goal support the life you want to build?",
            "What deeper value sits underneath this goal for you?",
        ],
        "next_step": [
            "What is the smallest useful next step you can take?",
            "What action can you complete soon to create forward movement?",
            "What realistic next step would help this goal feel active rather than abstract?",
            "How can you begin in a way that feels simple and sustainable?",
        ],
        "obstacles": [
            "What might get in the way, and how can you prepare for it kindly?",
            "What internal or external obstacle should you plan around now?",
            "Where do you usually get stuck when you pursue something meaningful?",
            "What support or structure would help you keep moving when resistance appears?",
        ],
    },
    "emotion_check_in": {
        "current_emotion": [
            "What emotion feels strongest in you right now?",
            "What feeling has been most present beneath the surface lately?",
            "If you pause honestly, what emotion needs to be named today?",
            "What emotional tone has followed you through most of today?",
        ],
        "trigger": [
            "What situation, thought, or memory may be shaping this feeling?",
            "What seems to have activated this emotional response today?",
            "When did you first notice this feeling becoming more present?",
            "What event or pattern may be connected to the emotion you are noticing?",
        ],
        "body_signal": [
            "How is this emotion showing up in your body?",
            "What physical signal tells you this feeling is present?",
            "Where do you notice tension, heaviness, or energy in your body right now?",
            "What body sensation helps you recognize this emotion more clearly?",
        ],
        "gentle_response": [
            "What would a gentle response to yourself look like right now?",
            "How can you meet this feeling with care instead of judgment?",
            "What supportive action would help you respond to yourself kindly today?",
            "What kind response would help this emotion feel acknowledged rather than ignored?",
        ],
    },
    "weekly_reset": {
        "week_summary": [
            "How would you describe this week in a few honest sentences?",
            "What overall theme or energy defined your week?",
            "What stands out most when you look back over the past seven days?",
            "How did this week feel emotionally, mentally, and practically?",
        ],
        "lesson_learned": [
            "What lesson are you taking from this week?",
            "What did this week teach you about your needs, habits, or priorities?",
            "What insight from this week deserves to stay with you?",
            "What did the past week reveal that you do not want to overlook?",
        ],
        "release": [
            "What do you want to release before the new week begins?",
            "What pressure, disappointment, or unfinished thought can you set down now?",
            "What are you ready to stop carrying into the coming week?",
            "What would create more space if you let it go today?",
        ],
        "next_focus": [
            "What deserves your focus in the week ahead?",
            "What intention would help next week feel more grounded and clear?",
            "What one focus could make your next week feel more aligned?",
            "How do you want to begin the coming week differently?",
        ],
    },
}
