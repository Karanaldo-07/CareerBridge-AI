# Security and privacy

## Choose the right surface

The [interactive project walkthrough](https://karanaldo-07.github.io/CareerBridge-AI/) serves three fictional profiles and fixed scenarios. It contains no résumé picker, text fields, sign-in, private data, database, API, tracking pixel or server-side computation. Python generates the examples from constants during the build. Each visitor changes only in-memory browser state. No identity system or tenant storage is needed for this design. Feedback creates a file with the path label and a selected category. No submission occurs.

GitHub serves static assets and may process IP addresses and request metadata under its [privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement). The page uses a restrictive meta CSP including connect-src 'none', no referrer and local fonts. GitHub controls response headers and platform throttling. The meta policy cannot enforce frame-ancestors. The optional nginx package adds explicit framing, type and permissions headers and a per-IP static request limit. No sensitive actions are offered on the demo.

## Private workstation

Run the FastAPI app only on 127.0.0.1, with no public tunnel, proxy, shared kiosk, LAN binding or port forwarding. Use a trusted computer and browser profile. Obtain permission before processing another person's information. Prefer redacted, fictional material. Close other extensions and screen sharing. Do not paste contact details, secrets or unrelated personal data.

- Reviewed text, PDFs, vacancy clauses, skills, study plans and edits move between the browser and the loopback service. The parser returns original text and evidence to the tab. There is no remote inference, profile database, app cookie, local storage or automatic résumé write. Access logging is disabled by the launch command. Browser history, crash dumps, swap, extensions, OS logs and files downloaded by the operator are outside this guarantee.
- Use **Clear session**, close the tab and stop the process between people. Delete exported files separately. The PDF deliberately omits free-form text and goals, but contains skill gaps and eligibility. Treat it as personal. Handle offline labels and optional data/evaluation.json separately. Keep those files outside Git. Ignored files are not encrypted storage.
- Only loopback hostnames are accepted. Origin and fetch-site checks, strict schemas, same-origin CSP, no-store, nosniff, denied framing and restricted permissions are enforced. POST capacity is four concurrent operations and 180 admissions per rolling minute per process. JSON bodies are capped at 1 MiB. Study plans allow up to 1,040 total hours. React renders evidence as text. No shell, SQL or prompt interpreter receives it.
- Text PDFs must be trusted, at most 5 MiB, ten pages and 50,000 extracted characters. The short-lived parser has a 12-second timeout and a Linux-only 512 MiB address-space ceiling. It shares the OS account. It is not a malware sandbox. Scanned or encrypted documents need manual handling. No OCR.
- No credentials are required. Never embed tokens in Vite variables or commit .env files. CI uses short-lived GitHub permissions, and only the publish job receives Pages write access. Review the generated static directory before sharing. Do not enable server-side uploads by changing a hostname check.

## Incident response and expansion

Stop the local service or unpublish Pages if unexpected data appears. Restrict further access, notify the responsible operator privately, revoke affected credentials at their issuer, assess affected records and relevant notification duties with counsel, and verify a clean rebuild before resuming. Report suspected issues privately to the repository owner without including personal documents or tokens. Do not attach sensitive material to public issues.

Before shared personal-data use, complete a jurisdiction-specific review, document purpose, consent or other legal basis, deletion and retention controls, add authenticated access with tenant isolation and authorization tests, TLS, redacted monitoring, per-user quotas, hardened isolated file scanning and incident drills. Validate accessibility and bias separately. These are release gates, not a compliance certificate.

Reference controls include [OWASP file handling](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) and [HTTP security headers](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html).

