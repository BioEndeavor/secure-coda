import re

from app.detection.patterns import PATTERNS


def is_valid_value(value) -> bool:
    return (
        value is not None
        and bool(str(value).strip())
        and str(value).strip().lower() != "[redacted]"
    )


def detect_by_pattern(value):
    if not is_valid_value(value):
        return []

    text = str(value)
    findings = []
    redacted_text = text

    for name, rule in PATTERNS.items():
        matches = list(re.finditer(rule["pattern"], text))

        matches = [
            match for match in matches
            if match.group("secret") != "[REDACTED]"
        ]

        if not matches:
            continue

        findings.append({
            "type": name,
            "severity": rule["severity"],
            "message": f"Potential {name} detected"
        })

        for match in matches:
            redacted_text = redacted_text.replace(
                match.group("secret"),
                "[REDACTED]"
            )

    for finding in findings:
        finding["redacted_text"] = redacted_text

    return findings