from io import BytesIO

import pytest
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from backend.resume import (
    MAX_BYTES,
    MAX_CHARS,
    MAX_PAGES,
    ResumeError,
    parse_pdf,
    parse_text,
)
from backend.skills import find_skills, normalize_skill


def pdf_bytes(*lines, encrypted=False):
    writer = PdfWriter()
    for line in lines:
        page = writer.add_blank_page(width=600, height=300)
        if not line:
            continue
        font = DictionaryObject({
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        })
        page[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): DictionaryObject({NameObject("/F1"): font}),
        })
        stream = DecodedStreamObject()
        stream.set_data(f"BT /F1 12 Tf 12 200 Td ({line}) Tj ET".encode("ascii"))
        page.replace_contents(stream)
    if encrypted:
        writer.encrypt("synthetic-test")
    buffer = BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def test_skill_spans_and_aliases():
    text = "Skills: React.js, JS, JavaScript, Power   BI, C++/C#, C Sharp, sklearn."
    draft = parse_text(text)
    assert draft.technical_skills == ["React", "JavaScript", "Power BI", "C++", "C#", "scikit-learn"]
    assert len(draft.mentions) == 8
    assert draft.mentions[0].text == "React.js"
    assert all(text[m.start:m.end] == m.text for m in draft.mentions)


@pytest.mark.parametrize("text, decision", [
    ("Technical Skills: JS, TS, React", "accept"),
    ("Completed TS training", "review"),
    ("Developed applications using TS and Angular", "accept"),
    ("Employee ID: TS-2026", "ignore"),
    ("Skills: TS", "accept"),
    ("Worked with TypeScript", "accept"),
])
def test_typescript_context(text, decision):
    draft = parse_text(text)
    suggested = "TypeScript" in (draft.technical_skills or [])
    flagged = any("TS" in warning.split() for warning in draft.warnings)
    assert suggested == (decision == "accept")
    assert flagged == (decision == "review")
    assert [m.canonical for m in draft.mentions].count("TypeScript") == int(suggested)


def test_frontend_framework_aliases():
    text = "Google Angular, angular, Vue.js, VueJS, Vue JS"
    draft = parse_text(text)
    assert draft.technical_skills == ["Angular", "Vue.js"]
    assert [text[m.start:m.end] for m in draft.mentions] == text.split(", ")
    assert not find_skills("AngularJS, VueX, VueXjs")


def test_boundaries_and_unknown_labels():
    assert not find_skills("NoSQL MySQLish JavaBeans C+++ C#ish résuméSQL SQL@domain.test")
    assert normalize_skill("  POSTGRES ") == "PostgreSQL"
    assert normalize_skill("power\tbi") == "Power BI"
    assert normalize_skill("unknown tool") is None
    assert [m.canonical for m in find_skills("MySQL, JavaScript")] == ["MySQL", "JavaScript"]


def test_contact_links_preserve_offsets_without_adding_skills():
    text = "github.com/user/python  sql.dev@example.test  https://site.test/java  Skills: C#"
    mentions = find_skills(text)
    assert [m.canonical for m in mentions] == ["C#"]
    assert text[mentions[0].start:mentions[0].end] == "C#"


def test_provisional_mentions_do_not_become_confirmed_facts():
    draft = parse_text("No Python experience. Studying B.Tech")
    assert draft.technical_skills == ["Python"]
    assert draft.warnings
    assert "confirmed_missing_skills" not in draft.model_dump()
    assert draft.experience_months is None


def test_explicit_facts_and_evidence():
    text = "B.Tech Computer Science\nGraduation year: 2026\nTotal experience: 1 year 6 months"
    draft = parse_text(text)
    assert draft.education == ["B.Tech"]
    assert draft.experience_months == 18
    assert draft.graduation_year == 2026
    assert draft.evidence["experience_months"] == ["Total experience: 1 year 6 months"]
    assert all(line in text for group in draft.evidence.values() for line in group)


@pytest.mark.parametrize("line,months", [
    ("Experience: 0 months", 0), ("Work experience: 2 years", 24),
    ("Internship: 6 months", None), ("Experience: 1.5 years", None),
    ("Experience: 1-3 years", None), ("2021-2023", None),
])
def test_experience_boundaries(line, months):
    draft = parse_text(line)
    assert draft.experience_months == months
    assert draft.education is draft.technical_skills is draft.graduation_year is None


def test_conflicting_fields():
    draft = parse_text("Experience: 1 year\nExperience: 2 years\nGraduation year: 2025\nGraduation year: 2026")
    assert draft.experience_months is draft.graduation_year is None
    assert len(draft.evidence["graduation_year"]) == 2
    assert any("Conflicting" in warning for warning in draft.warnings)


def test_pdf_pages():
    draft = parse_pdf(pdf_bytes("Python, PostgreSQL", "", "Experience: 12 months"))
    assert draft.technical_skills == ["Python", "PostgreSQL"]
    assert draft.experience_months == 12
    assert any("page(s) 2" in warning for warning in draft.warnings)


@pytest.mark.parametrize("data,message", [
    (b"plain text", "PDF"), (b"%PDF-broken", "Cannot read"),
    (pdf_bytes(""), "No readable text"), (pdf_bytes("", encrypted=True), "Encrypted"),
    (pdf_bytes(*([""] * (MAX_PAGES + 1))), "pages"),
])
def test_pdf_errors(data, message):
    with pytest.raises(ResumeError, match=message):
        parse_pdf(data)


def test_size_limits_and_empty_text():
    with pytest.raises(ResumeError, match="MiB"):
        parse_pdf(b"%PDF-" + b"x" * MAX_BYTES)
    with pytest.raises(ResumeError, match="characters"):
        parse_text("x" * (MAX_CHARS + 1))
    with pytest.raises(ResumeError, match="No readable"):
        parse_text("  \n ")
