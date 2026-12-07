import os
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


def upload_directory() -> Path:
    configured = os.getenv("TEMP_UPLOAD_DIR")
    directory = Path(configured) if configured else Path(tempfile.gettempdir()) / "image-evidence-assistant"
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    return directory


@contextmanager
def temporary_upload(content: bytes) -> Iterator[Path]:
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb", dir=upload_directory(), prefix="upload-", suffix=".tmp", delete=False
        ) as temporary_file:
            temporary_file.write(content)
            temporary_path = Path(temporary_file.name)
        yield temporary_path
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
