from typing import Tuple

from .taxonomy import CATEGORY_KEYWORDS


def classify_category(subject: str, description: str) -> Tuple[str, float]:
    text = f"{subject} {description}".lower()
    scores = {category: 0 for category in CATEGORY_KEYWORDS}

    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                scores[category] += 1

    best_category = max(scores, key=scores.get)
    best_score = scores[best_category]
    total_hits = sum(scores.values())

    if best_score == 0:
        return "General Inquiry", 0.5

    confidence = 0.6 + (best_score / max(total_hits, 1)) * 0.4
    confidence = round(min(confidence, 0.99), 2)

    if best_category == "General Inquiry":
        confidence = min(confidence, 0.7)

    return best_category, confidence
