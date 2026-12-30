import re
from io import BytesIO

from pypdf import PdfReader

from .schemas import Schema
from .skills import SkillMention, find_skills

MAX_BYTES = 5 * 1024 * 1024
MAX_PAGES = 10
MAX_CHARS = 50_000


class ResumeError(ValueError):
    """Unreadable resume input."""


class ResumeDraft(Schema):
    # Offsets include page separators.
    text: str
    technical_skills: list[str] | None
    mentions: list[SkillMention]
    review_skills: list[str]
    education: list[str] | None
    experience_months: int | None
    graduation_year: int | None
    evidence: dict[str, list[str]]
    warnings: list[str]


_REVIEW = re.compile(
    r"\b(?:no|not|never|haven['’]t|hasn['’]t|didn['’]t|don['’]t|can['’]t|without|lack|lacking|studying|learning to use|currently learning|"
    r"plan(?:ning)? to|intend to|want to|will|would like to|hope to|aspiring|beginning to learn)\b",
    re.IGNORECASE,
)


def review_skills(text, mentions):
    """Keep every mention for review. Hold back uncertain suggestions in the UI."""
    uncertain = {}
    for m in mentions:
        before = text[max(0, m.start - 100) : m.start]
        clause = re.split(r"[\n;!?]|\.\s+", before)[-1]
        after = text[m.end : m.end + 50]
        if _REVIEW.search(clause) or re.match(
            r"\s*(?:[-:–]\s*)?(?:not yet|planned|no experience|is on my learning list|is unfamiliar)\b",
            after,
            re.IGNORECASE,
        ):
            uncertain[m.canonical] = None
    return list(uncertain)


_DEGREES = {
    "B.E.": r"b\.e|bachelor of engineering",
    "B.Tech": r"b\.?\s*tech|bachelor of technology",
    "M.Tech": r"m\.?\s*tech|master of technology",
    "B.Sc": r"b\.?\s*sc|bachelor of science",
    "M.Sc": r"m\.?\s*sc|master of science",
    "BCA": r"b\.?c\.?a|bachelor of computer applications",
    "MCA": r"m\.?c\.?a|master of computer applications",
    "Diploma": r"diploma",
}
# Never infer experience from dates.
_EXPERIENCE = re.compile(
    r"(?:total\s+)?(?:work\s+|professional\s+)?experience\s*[:\-]\s*"
    r"(?:(?P<years>\d{1,2})\s*(?:years?|yrs?)\b\s*)?"
    r"(?:(?P<months>\d{1,3})\s*(?:months?|mos?))?\.?",
    re.IGNORECASE,
)
_YEAR = re.compile(
    r"(?:graduation year|year of graduation)\s*[:\-]\s*((?:19|20)\d{2})", re.IGNORECASE
)


def parse_text(text: str) -> ResumeDraft:
    if not text.strip():
        raise ResumeError("No readable text. Paste the resume as plain text.")
    if len(text) > MAX_CHARS:
        raise ResumeError(f"Resume exceeds {MAX_CHARS} characters.")

    warnings = [
        "Review all suggestions. Mentions may be negated or describe ongoing study."
    ]

    mentions = find_skills(text, warnings=warnings)
    labels = list(dict.fromkeys(m.canonical for m in mentions))
    evidence = {"education": [], "experience_months": [], "graduation_year": []}
    degrees = []
    totals, years = set(), set()

    for raw in text.splitlines():
        line = raw.strip()
        for label, pattern in _DEGREES.items():
            if re.search(r"\b(?:" + pattern + r")\b", line, re.IGNORECASE):
                if label not in degrees:
                    degrees.append(label)
                if not evidence["education"] or evidence["education"][-1] != line:
                    evidence["education"].append(line)

        match = _EXPERIENCE.fullmatch(line)
        if match and any(match.groups()):
            totals.add(12 * int(match["years"] or 0) + int(match["months"] or 0))
            evidence["experience_months"].append(line)
        year = _YEAR.fullmatch(line)
        if year:
            years.add(int(year[1]))
            evidence["graduation_year"].append(line)

    if len(totals) > 1 or len(years) > 1:
        warnings.append(
            "Conflicting totals or years were left unknown. Review the evidence."
        )
    return ResumeDraft(
        text=text,
        technical_skills=labels or None,
        mentions=mentions,
        review_skills=review_skills(text, mentions),
        education=degrees or None,
        evidence=evidence,
        warnings=warnings,
        experience_months=next(iter(totals)) if len(totals) == 1 else None,
        graduation_year=next(iter(years)) if len(years) == 1 else None,
    )


def parse_pdf(data: bytes) -> ResumeDraft:
    if len(data) > MAX_BYTES or not data.startswith(b"%PDF-"):
        raise ResumeError("Use a PDF up to 5 MiB or paste plain text.")
    pages = []
    blank = []
    remaining = MAX_CHARS
    try:
        reader = PdfReader(BytesIO(data))
        if reader.is_encrypted:
            raise ResumeError("Encrypted PDF. Paste plain text instead.")
        if len(reader.pages) > MAX_PAGES:
            raise ResumeError(f"Use at most {MAX_PAGES} pages or paste plain text.")
        for number, page in enumerate(reader.pages, 1):
            content = page.extract_text() or ""
            remaining -= len(content)
            if remaining < 0:
                raise ResumeError(f"Resume exceeds {MAX_CHARS} characters.")
            if not content.strip():
                blank.append(str(number))
            pages.append(content)
    except ResumeError:
        raise
    except Exception as exc:
        # PDF decoders raise several exception types.
        raise ResumeError("Cannot read this PDF. Paste plain text instead.") from exc

    draft = parse_text("\n\f\n".join(pages))
    if blank:
        draft.warnings.append(
            "No text on page(s) " + ", ".join(blank) + ". Check for scans."
        )
    return draft


if __name__ == "__main__":
    import argparse
    import sys
    from pathlib import Path

    parser = argparse.ArgumentParser(
        description="Preview a local resume draft or paste text via stdin."
    )
    parser.add_argument("--pdf", type=Path)
    args = parser.parse_args()
    try:
        if args.pdf:
            with args.pdf.open("rb") as source:
                preview = parse_pdf(source.read(MAX_BYTES + 1))
        else:
            preview = parse_text(sys.stdin.read(MAX_CHARS + 1))
    except (ResumeError, OSError) as error:
        parser.error(str(error))
    print(preview.model_dump_json(exclude={"text"}, indent=2))
