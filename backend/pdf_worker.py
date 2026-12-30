"""Parse one local PDF in a short-lived process. No files or child logs."""

import subprocess
import sys
from pathlib import Path

from .resume import ResumeDraft, ResumeError


def read_pdf(raw: bytes) -> ResumeDraft:
    try:
        result = subprocess.run(
            [sys.executable, "-m", "backend.pdf_worker"],
            cwd=Path(__file__).resolve().parents[1],
            input=raw,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=12,
            check=True,
        )
    except subprocess.TimeoutExpired:
        raise ResumeError(
            "PDF processing timed out. Paste plain text instead."
        ) from None
    except (OSError, subprocess.CalledProcessError):
        raise ResumeError("Cannot read this PDF. Paste plain text instead.") from None
    if result.stdout.startswith(b"!"):
        raise ResumeError(result.stdout[1:].decode("utf-8"))
    return ResumeDraft.model_validate_json(result.stdout)


if __name__ == "__main__":
    from .resume import parse_pdf

    if sys.platform.startswith("linux"):
        import resource

        _, hard = resource.getrlimit(resource.RLIMIT_AS)
        limit = 512 * 1024 * 1024
        resource.setrlimit(
            resource.RLIMIT_AS, (limit if hard < 0 else min(limit, hard), hard)
        )
    try:
        draft = parse_pdf(sys.stdin.buffer.read())
        sys.stdout.buffer.write(draft.model_dump_json().encode())
    except ResumeError as exc:
        sys.stdout.buffer.write(b"!" + str(exc).encode())
