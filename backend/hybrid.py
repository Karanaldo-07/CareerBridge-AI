import re
from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .catalog import RoleProfile, load_profiles
from .recommendation import (
    build_role_recommendation,
    normalize_candidate_skills,
    normalize_missing_skills,
)
from .schemas import CandidateProfile

_CONTACT = re.compile(
    r"(?<!\S)\S+@\S+|(?:https?://|www\.|github\.com/|linkedin\.com/)\S+"
    r"|\b(?:[\w-]+\.)+(?:com|org|net|io|dev|in|edu)\b\S*"
    r"|\+?\d[\d(). -]{6,}\d", re.IGNORECASE
)


def _reviewed_text(candidate: CandidateProfile, experience_text: str) -> str:
    """Use reviewed text only."""
    parts = [experience_text]
    for project in candidate.projects or []:
        parts.extend([project.title, project.description or ""])
    return _CONTACT.sub(" ", "\n".join(parts))


class HybridEngine:
    def __init__(self, roles: list[RoleProfile]):
        if not roles or len({r.occupation.code for r in roles}) != len(roles):
            raise ValueError("Provide a nonempty catalog with unique role codes")
        self._roles = tuple(r.model_copy(deep=True) for r in roles)
        self._vectorizer = TfidfVectorizer(stop_words="english", norm="l2")
        descriptions = [r.occupation.description for r in self._roles]
        analyzer = self._vectorizer.build_analyzer()
        self._matrix = None
        if any(analyzer(doc) for doc in descriptions):
            self._matrix = self._vectorizer.fit_transform(descriptions)
            self._terms = self._vectorizer.get_feature_names_out()

    def _text_matches(self, text: str, target_text: str | None = None) -> list[tuple[float | None, list[str]]]:
        if self._matrix is None:
            return [(None, [])] * (1 if target_text is not None else len(self._roles))
        matrix = (self._matrix if target_text is None else
                  self._vectorizer.transform([_CONTACT.sub(" ", target_text)]))
        vector = self._vectorizer.transform([text])
        if not vector.nnz:
            return [(None, []) for _ in range(matrix.shape[0])]
        similarities = cosine_similarity(vector, matrix)[0]
        matches = []
        for i, value in enumerate(similarities):
            target = matrix.getrow(i)
            if not target.nnz:
                matches.append((None, []))
                continue
            # Term products sum to cosine similarity.
            overlap = vector.multiply(target).tocoo()
            terms = sorted(
                zip(overlap.col, overlap.data),
                key=lambda pair: (-pair[1], self._terms[pair[0]]),
            )
            matches.append((min(1.0, max(0.0, float(value))),
                            [str(self._terms[j]) for j, _ in terms]))
        return matches

    def job_overlap(self, candidate: CandidateProfile, experience_text: str, job_text: str):
        return self._text_matches(_reviewed_text(candidate, experience_text), job_text)[0]

    def rank(self, candidate: CandidateProfile, *, experience_text: str = "") -> dict:
        known = normalize_candidate_skills(candidate)
        if known and known.intersection(normalize_missing_skills(candidate)):
            raise ValueError("Resolve conflicting confirmed and missing skill aliases before ranking")

        text_matches = self._text_matches(_reviewed_text(candidate, experience_text))
        ranked, unranked = [], []
        for role, (similarity, terms) in zip(self._roles, text_matches):
            row = build_role_recommendation(candidate, role)
            coverage = row["skill_coverage"]
            row.update(
                text_similarity=similarity, overlapping_terms=terms,
                skill_points=None, text_points=None, compatibility=None,
            )
            if coverage is not None and similarity is not None:
                row["mode"] = "hybrid"
                row["skill_points"] = 70 * coverage
                row["text_points"] = 30 * similarity
                row["compatibility"] = row["skill_points"] + row["text_points"]
                ranked.append(row)
            else:
                if coverage is not None:
                    row["mode"] = "skills_only"
                elif similarity is not None:
                    row["mode"] = "text_only"
                else:
                    row["mode"] = "unavailable"
                unranked.append(row)

        ranked.sort(key=lambda row: (-row["compatibility"], row["role_code"]))
        unranked.sort(key=lambda row: row["role_code"])
        return {"ranked": ranked, "unranked": unranked}


@lru_cache(maxsize=1)
def default_engine() -> HybridEngine:
    return HybridEngine(list(load_profiles().values()))
