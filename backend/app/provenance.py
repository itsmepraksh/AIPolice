from pathlib import Path
from typing import Literal


ProvenanceStatus = Literal["valid", "invalid", "absent", "unsupported", "error"]

# These markers identify a possible C2PA/JUMBF payload. They do not validate it.
_CREDENTIAL_MARKERS = (b"c2pa", b"jumbf")


def inspect_provenance(path: Path) -> dict[str, str]:
    """Conservatively detect supported credential markers without claiming validity."""
    try:
        content = path.read_bytes()
    except OSError:
        return {
            "status": "error",
            "summary": "The temporary file could not be inspected.",
        }

    if not any(marker in content.lower() for marker in _CREDENTIAL_MARKERS):
        return {
            "status": "absent",
            "summary": "No supported C2PA/JUMBF credential marker was found.",
        }

    return {
        "status": "unsupported",
        "summary": "A possible C2PA/JUMBF marker was found, but verification is unavailable.",
    }
