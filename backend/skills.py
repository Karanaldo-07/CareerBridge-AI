import re

from .schemas import Schema

ALIASES = {
    "Python": (),
    "Java": (),
    "C++": (),
    "C#": ("C Sharp",),
    "JavaScript": ("JS",),
    "TypeScript": ("TS",),
    "SQL": ("Structured Query Language",),
    "MySQL": (),
    "PostgreSQL": ("Postgres",),
    "SQLite": (),
    "MongoDB": (),
    "React": ("React.js", "ReactJS"),
    "Node.js": ("NodeJS", "Node JS"),
    "Angular": ("Google Angular",),
    "Vue.js": ("VueJS", "Vue JS"),
    "HTML": (),
    "CSS": (),
    "FastAPI": (),
    "Django": (),
    "Flask": (),
    "Git": (),
    "GitHub": (),
    "Docker": (),
    "Linux": (),
    "NumPy": (),
    "pandas": (),
    "scikit-learn": ("sklearn", "scikit learn"),
    "TensorFlow": (),
    "PyTorch": (),
    "Power BI": ("PowerBI", "Power-BI"),
    "Excel": ("Microsoft Excel",),
    "Machine Learning": (),
}


# Freeze the historical importer, whose selections and counts are audited.
ORIGINAL_SKILLS = frozenset(ALIASES)
ALIASES.update(
    {
        "AWS": ("Amazon Web Services",),
        "Azure": ("Microsoft Azure",),
        "GCP": ("Google Cloud", "Google Cloud Platform"),
        "Kubernetes": ("K8s",),
        "CI/CD": ("CI CD", "CI-CD", "continuous integration", "continuous delivery"),
        "Spark": ("Apache Spark", "PySpark"),
        "Airflow": ("Apache Airflow",),
        "Kafka": ("Apache Kafka",),
        "ETL": ("extract transform load",),
        "Power Query": ("PowerQuery",),
        "DAX": ("Data Analysis Expressions",),
        "Tableau": ("Tableau Desktop",),
        "SQL Server": ("Microsoft SQL Server", "MSSQL"),
        "REST API": ("REST APIs", "RESTful APIs", "RESTful API", "REST"),
        "Next.js": ("NextJS", "Next JS"),
        "Express.js": ("ExpressJS", "Express JS"),
        "Tailwind CSS": ("Tailwind",),
        "Spring Boot": ("SpringBoot",),
        "React Native": ("ReactNative",),
        "Go": ("Golang",),
        "R": ("R language",),
        "NLP": ("natural language processing",),
        "Generative AI": ("GenAI", "Gen AI"),
        "LLM": ("LLMs", "large language model", "large language models"),
        "RAG": ("retrieval augmented generation", "retrieval-augmented generation"),
        "Deep Learning": ("deep-learning",),
        "Transformers": ("Hugging Face Transformers",),
        "IAM": ("identity and access management", "AWS IAM"),
        "Active Directory": ("Microsoft Active Directory",),
        "SIEM": ("security information and event management",),
        "Oracle Database": ("Oracle DB", "Oracle RDBMS"),
        "PL/SQL": ("PLSQL",),
        "pytest": ("py.test",),
        "Selenium": ("Selenium WebDriver",),
        "GitHub Actions": ("Github Actions",),
        "Data Modeling": ("data modelling",),
        "Requirements Analysis": ("requirements gathering", "requirements elicitation"),
        "User Stories": ("user story",),
        "Incident Response": ("incident handling",),
        "Troubleshooting": ("technical troubleshooting",),
        "Model Monitoring": ("model drift monitoring",),
        "A/B Testing": ("AB testing",),
        "Statistics": ("statistical analysis",),
        "Data Visualization": ("data visualisation",),
        "TCP/IP": ("TCP IP",),
        "Networking": ("computer networks",),
        "Windows Server": ("Microsoft Windows Server",),
        "Bash": ("shell scripting",),
        "OOP": ("object oriented programming", "object-oriented programming"),
        "Data Structures": ("DSA", "data structures and algorithms"),
    }
)
ALIASES.update(
    {
        name: ()
        for name in [
            "Terraform",
            "Jenkins",
            "Ansible",
            "Helm",
            "Grafana",
            "Prometheus",
            "Redis",
            "Snowflake",
            "Hadoop",
            "dbt",
            "BigQuery",
            "Databricks",
            "Matplotlib",
            "Seaborn",
            "SciPy",
            "Keras",
            "LangChain",
            "LlamaIndex",
            "MLflow",
            "Kubeflow",
            "MLOps",
            "FastText",
            "OpenCV",
            "PowerShell",
            "ServiceNow",
            "Jira",
            "Confluence",
            "Splunk",
            "Wireshark",
            "DNS",
            "DHCP",
            "VPN",
            "Firewall",
            "BPMN",
            "Agile",
            "Scrum",
            "UML",
            "Postman",
            "Playwright",
            "Cypress",
            "JUnit",
            "TestNG",
            "JMeter",
            "JUnit 5",
            "Appium",
            "GraphQL",
            "Redux",
            "Bootstrap",
            "Figma",
            "Accessibility",
            "PHP",
            "Laravel",
            "Ruby",
            "Kotlin",
            "Rust",
            "Scala",
            ".NET",
            "ASP.NET",
            "Microservices",
            "Unit Testing",
            "Data Warehousing",
            "Backup and Recovery",
            "Query Optimization",
            "Vector Databases",
        ]
    }
)
ALIASES["Machine Learning"] = ("ML", "machine-learning")
ALIASES["Python"] = ("Python3", "Python 3")
ALIASES["JavaScript"] += ("ECMAScript",)


class SkillMention(Schema):
    canonical: str
    start: int
    end: int
    text: str


def _key(label: str) -> str:
    return " ".join(label.casefold().split())


def _index_aliases() -> dict[str, str]:
    labels = {}
    for canonical, alternatives in ALIASES.items():
        for label in (canonical, *alternatives):
            key = _key(label)
            if key in labels and labels[key] != canonical:
                raise ValueError(f"Conflicting skill alias: {label}")
            labels[key] = canonical
    return labels


_LABELS = _index_aliases()
_OPTIONS = "|".join(
    re.escape(alias).replace(r"\ ", r"[^\S\r\n]+")
    for alias in sorted(_LABELS, key=len, reverse=True)
)
_PATTERN = re.compile(r"(?<![\w+#@])(?ai:" + _OPTIONS + r")(?![\w+#@])")
_CONTACT = re.compile(
    r"(?:\b(?:https?://|www\.|github\.com/|linkedin\.com/)\S+|(?<![\w.+-])[\w.+-]+@[\w.-]+)",
    re.IGNORECASE,
)


def normalize_skill(label: str) -> str | None:
    return _LABELS.get(_key(label))


def classify_ts_context(line: str, start: int) -> str:

    if start + 3 < len(line) and line[start + 2] == "-" and line[start + 3].isdigit():
        return "ignore"

    sentence_start = 0
    sentence_end = len(line)

    for boundary in re.finditer(r"[.!?]\s+", line):
        if boundary.end() <= start:
            sentence_start = boundary.end()

        elif boundary.start() > start:
            sentence_end = boundary.start()
            break

    sentence = line[sentence_start:sentence_end]
    normalized_sentence = sentence.casefold()

    skill_headings = (
        "skills:",
        "technical skills:",
        "programming languages:",
        "technologies:",
    )

    if normalized_sentence.strip().startswith(skill_headings):
        return "accept"

    technical_keywords = (
        "react",
        "javascript",
        "angular",
        "node.js",
        "next.js",
        "vue.js",
        "typescript",
    )

    if any(
        re.search(r"\b" + re.escape(keyword) + r"\b", normalized_sentence)
        for keyword in technical_keywords
    ):
        return "accept"

    return "review"


def find_skills(text: str, warnings: list[str] | None = None) -> list[SkillMention]:
    # Mask contacts without changing offsets.
    searchable = _CONTACT.sub(lambda match: "|" * len(match[0]), text)

    mentions = []

    for m in _PATTERN.finditer(searchable):
        if m[0].casefold() in {
            "go",
            "r",
            "rest",
            "ml",
            "rag",
            "spark",
            "rust",
            "playwright",
            "transformers",
        }:
            nearby = searchable[max(0, m.start() - 55) : m.end() + 55]
            if not re.search(
                r"skills:|technologies:|programming|developer|built|implemented|using |language|framework|microservice|api\b|model|python|sql\b|kafka|pandas|test automation|browser checks|pipeline|retrieval|llm|trained|engineering",
                nearby,
                re.IGNORECASE,
            ):
                if warnings is not None:
                    warning = (
                        f"Check ambiguous mention of {_LABELS[_key(m[0])]} manually."
                    )
                    if warning not in warnings:
                        warnings.append(warning)
                continue
            if m[0].lower() in {"go", "rest", "ml", "rag", "r"} and m[0] not in {
                "Go",
                "GO",
                "REST",
                "ML",
                "RAG",
                "R",
            }:
                continue

        if m[0].casefold() == "ts":
            line_start = searchable.rfind("\n", 0, m.start()) + 1

            line_end = searchable.find("\n", m.end())

            if line_end == -1:
                line_end = len(searchable)

            line = searchable[line_start:line_end]

            relative_start = m.start() - line_start

            decision = classify_ts_context(line, relative_start)

            if decision == "review" and warnings is not None:
                warning = (
                    "Ambiguous TS mention. Please confirm whether it means TypeScript."
                )

                if warning not in warnings:
                    warnings.append(warning)

            if decision != "accept":
                continue

        mention = SkillMention(
            canonical=_LABELS[_key(m[0])], start=m.start(), end=m.end(), text=m[0]
        )

        mentions.append(mention)

    return mentions
