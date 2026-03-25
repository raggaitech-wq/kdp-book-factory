from __future__ import annotations

TEMPLATE_SPECS: dict[str, dict[str, object]] = {
    "intro_instruction": {
        "block_type": "prompt_group",
        "slot_order": ["welcome_message", "how_to_use", "encouragement"],
    },
    "values_focus": {
        "block_type": "prompt_group",
        "slot_order": ["core_values", "current_focus", "intention"],
    },
    "daily_reflection": {
        "block_type": "prompt_group",
        "slot_order": ["prompt_1", "prompt_2", "prompt_3", "free_write"],
    },
    "gratitude_log": {
        "block_type": "prompt_group",
        "slot_order": ["gratitude_1", "gratitude_2", "gratitude_3", "reflection_note"],
    },
    "goal_clarity": {
        "block_type": "prompt_group",
        "slot_order": ["priority_goal", "why_it_matters", "next_step", "obstacles"],
    },
    "emotion_check_in": {
        "block_type": "prompt_group",
        "slot_order": ["current_emotion", "trigger", "body_signal", "gentle_response"],
    },
    "weekly_reset": {
        "block_type": "prompt_group",
        "slot_order": ["week_summary", "lesson_learned", "release", "next_focus"],
    },
}
