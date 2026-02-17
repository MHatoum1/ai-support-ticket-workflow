import re
import unicodedata
from typing import Dict, Tuple

from models.preprocessing import PreprocessInput, PreprocessResult


class PreprocessingPipeline:
    """Pipeline for cleanup, normalization, and basic language handling."""

    _SECTION_PATTERNS = {
        "issue": re.compile(r"(?:issue|problem)\s*:\s*(.+?)(?=\n\w+\s*:|$)", re.IGNORECASE | re.DOTALL),
        "impact": re.compile(r"impact\s*:\s*(.+?)(?=\n\w+\s*:|$)", re.IGNORECASE | re.DOTALL),
        "steps_to_reproduce": re.compile(r"(?:steps|repro|steps to reproduce)\s*:\s*(.+?)(?=\n\w+\s*:|$)", re.IGNORECASE | re.DOTALL),
        "environment": re.compile(r"environment\s*:\s*(.+?)(?=\n\w+\s*:|$)", re.IGNORECASE | re.DOTALL),
    }

    _SPANISH_HINTS = ("hola", "gracias", "error", "produccion", "produccion", "cuenta")
    _FRENCH_HINTS = ("bonjour", "merci", "erreur", "compte", "production")

    _TRANSLATION_MAP = {
        "es": {
            "hola": "hello",
            "gracias": "thanks",
            "error": "error",
            "cuenta": "account",
            "produccion": "production",
            "produccion": "production",
            "caido": "down",
        },
        "fr": {
            "bonjour": "hello",
            "merci": "thanks",
            "erreur": "error",
            "compte": "account",
            "panne": "outage",
        },
    }

    def process(self, payload: PreprocessInput) -> PreprocessResult:
        clean_subject = self._cleanup(payload.subject)
        clean_description = self._cleanup(payload.description)

        language = self._detect_language(f"{clean_subject} {clean_description}")
        translation_applied = language in self._TRANSLATION_MAP
        if translation_applied:
            clean_description = self._translate_heuristic(clean_description, language)

        normalized_text = self._normalize(f"{clean_subject}\n{clean_description}")
        sections = self._extract_sections(clean_description)

        return PreprocessResult(
            ticket_id=payload.ticket_id,
            language=language,
            translation_applied=translation_applied,
            clean_subject=clean_subject,
            clean_description=clean_description,
            normalized_text=normalized_text,
            sections=sections,
        )

    def _cleanup(self, text: str) -> str:
        text = text.replace("\r\n", "\n")
        text = self._remove_signature(text)
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def _remove_signature(self, text: str) -> str:
        markers = ["\n--\n", "\nthanks,", "\nregards,", "\nsent from my"]
        lowered = text.lower()
        cut_points = [lowered.find(marker) for marker in markers if lowered.find(marker) != -1]
        if not cut_points:
            return text
        return text[: min(cut_points)].strip()

    def _normalize(self, text: str) -> str:
        text = unicodedata.normalize("NFKC", text)
        text = text.lower()
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def _detect_language(self, text: str) -> str:
        lowered = text.lower()
        if any(hint in lowered for hint in self._SPANISH_HINTS):
            return "es"
        if any(hint in lowered for hint in self._FRENCH_HINTS):
            return "fr"
        return "en"

    def _translate_heuristic(self, text: str, language: str) -> str:
        translated = text
        mapping = self._TRANSLATION_MAP.get(language, {})
        for source, target in mapping.items():
            translated = re.sub(rf"\b{re.escape(source)}\b", target, translated, flags=re.IGNORECASE)
        return translated

    def _extract_sections(self, text: str) -> Dict[str, str]:
        sections: Dict[str, str] = {}
        for key, pattern in self._SECTION_PATTERNS.items():
            match = pattern.search(text)
            if match:
                sections[key] = re.sub(r"\s+", " ", match.group(1)).strip()
        return sections


