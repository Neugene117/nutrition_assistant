"""CONTROL STRATEGY - decides what the system should do next.

A priority-ordered set of condition -> action rules is matched against the current situation.
All matching actions form the conflict set; the highest priority wins, and the choice is explained.
"""
ACTIONS = [
 (100, "give_safety_support", lambda s: s.get("safety"), "The message suggests a health risk, so support comes before any nutrition task."),
 (95, "refer_to_professional", lambda s: s.get("intent") == "medical_advice", "Diagnosis and treatment questions need a health professional."),
 (90, "clarify_food", lambda s: s.get("intent") == "log_meal" and s.get("unknown_foods"), "A food name was not recognised with enough certainty."),
 (85, "confirm_food", lambda s: s.get("intent") == "log_meal" and s.get("uncertain_foods"), "A food name is only a probable match, so it must be confirmed."),
 (80, "ask_quantity", lambda s: s.get("intent") == "log_meal" and s.get("foods") and s.get("missing_quantity"), "The amount eaten is missing."),
 (75, "record_meal", lambda s: s.get("intent") == "log_meal" and s.get("foods"), "Food and amount are both known, so the meal can be recorded."),
 (72, "ask_food", lambda s: s.get("intent") == "log_meal", "The user wants to record a meal but named no food."),
 (70, "clarify_intent", lambda s: s.get("intent_confidence", 1) < s.get("min_confidence", 0.0), "The question was not understood with enough certainty."),
 (65, "request_profile", lambda s: s.get("intent") == "make_plan" and not s.get("profile_complete"), "A personal plan needs age, sex, height and weight."),
 (60, "generate_plan", lambda s: s.get("intent") == "make_plan", "The profile is complete, so a plan can be generated."),
 (55, "recommend_foods", lambda s: s.get("intent") == "recommend", "The user asked for suggestions."),
 (50, "ask_food", lambda s: s.get("needs_food") and not s.get("foods"), "The question needs a food name and none was found."),
 (45, "ask_nutrient", lambda s: s.get("needs_nutrient") and not s.get("nutrients"), "The question needs a nutrient name and none was found."),
 (10, "answer_question", lambda s: True, "Enough information is available to answer."),
]


def decide(situation: dict) -> dict:
    conflict = [(p, a, why) for p, a, cond, why in ACTIONS if cond(situation)]
    p, action, why = max(conflict, key=lambda c: c[0])
    return dict(action=action, reason=why, priority=p, considered=[dict(action=a, priority=pr) for pr, a, _ in conflict])
