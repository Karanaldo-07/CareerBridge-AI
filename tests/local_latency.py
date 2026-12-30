"""Optional sequential local measurements using only fictional inputs."""

from math import ceil
from statistics import median
from time import perf_counter

import httpx
from test_resume import pdf_bytes

SUMMARY = "Develop interactive web interfaces and websites."
TEXT = "Skills: HTML, CSS, JavaScript, Git\nExperience: 0 months\nProject: " + SUMMARY
PAYLOAD = {
    "expanded": True,
    "candidate": {
        "technical_skills": ["HTML", "CSS", "JavaScript", "Git"],
        "confirmed_missing_skills": ["SQL"],
    },
    "experience_text": SUMMARY,
    "job": {
        "text": SUMMARY + " JavaScript preferred. SQL required.",
        "skills": ["JavaScript", "SQL"],
        "mandatory": ["SQL"],
        "excerpt": "SQL required.",
    },
    "additions": ["SQL"],
}
TASK = {
    "skill": "SQL",
    "gain": 35,
    "hours": 5,
    "mandatory": True,
    "deliverable": "Join orders and customers",
}


def measure(client, name, method, path, count=30, **kwargs):
    times = []
    for _ in range(count + 1):
        start = perf_counter()
        response = client.request(method, path, **kwargs)
        response.raise_for_status()
        response.json()
        times.append((perf_counter() - start) * 1000)
    warmup = times.pop(0)
    p95 = sorted(times)[ceil(count * 0.95) - 1]
    print(
        f"{name:12} n={count} first={warmup:.2f} median={median(times):.2f} p95={p95:.2f} ms"
    )


if __name__ == "__main__":
    with httpx.Client(
        base_url="http://127.0.0.1:8000", trust_env=False, timeout=20
    ) as client:
        measure(client, "skills", "GET", "/skills")
        measure(
            client,
            "text",
            "POST",
            "/parse",
            content=TEXT,
            headers={"Content-Type": "text/plain"},
        )
        measure(client, "analysis", "POST", "/analyze", json=PAYLOAD)
        measure(
            client, "plan", "POST", "/plan", json={"tasks": [TASK], "weekly_hours": 3}
        )
        measure(client, "evaluation", "GET", "/evaluation")
        measure(
            client,
            "pdf",
            "POST",
            "/parse",
            10,
            content=pdf_bytes("Skills: Python, SQL"),
            headers={"Content-Type": "application/pdf"},
        )
