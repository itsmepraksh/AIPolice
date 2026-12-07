import hashlib
from uuid import UUID

from fastapi import FastAPI, File, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from PIL import Image, UnidentifiedImageError

from app.cases import create_case, fetch_case, save_file_facts
from app.database import check_database
from app.metadata import inspect_metadata
from app.provenance import inspect_provenance
from app.temp_uploads import temporary_upload


app = FastAPI(
    title="Image Evidence Assistant API",
    version="0.1.0",
    description="Human-reviewed image evidence records and supported provenance checks.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
SUPPORTED_FORMATS = {"JPEG", "PNG"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "api"}


@app.get("/api/v1/health")
def api_health() -> dict[str, str | dict[str, str]]:
    try:
        database_status = "ok" if check_database() else "error"
    except Exception:
        database_status = "unavailable"

    overall_status = "ok" if database_status == "ok" else "degraded"
    return {
        "status": overall_status,
        "service": "image-evidence-api",
        "dependencies": {"database": database_status},
    }


def provenance_summary(provenance_status: str) -> str:
    summaries = {
        "valid": "A supported credential was reported as valid by the verifier.",
        "invalid": "A supported credential was reported as invalid by the verifier.",
        "absent": "No supported provenance credential was found.",
        "unsupported": "A possible credential marker was found, but verification is unavailable.",
        "error": "The provenance check could not be completed.",
    }
    return summaries.get(provenance_status, "The provenance result is unavailable.")


@app.get("/api/v1/cases/{case_id}")
def get_case_endpoint(case_id: UUID) -> dict:
    try:
        case = fetch_case(case_id)
    except Exception:
        raise HTTPException(status_code=503, detail="Case storage is temporarily unavailable")

    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")

    return {
        "case_id": case["case_id"],
        "status": case["status"],
        "outcome": "inconclusive",
        "file_facts": {
            "format": case["file_format"],
            "dimensions": {"width": case["width"], "height": case["height"]},
            "byte_size": case["file_size_bytes"],
            "sha256": case["sha256"],
        },
        "metadata_summary": case["metadata_summary"],
        "provenance": {
            "status": case["provenance_status"],
            "summary": provenance_summary(case["provenance_status"]),
        },
        "limitations": [
            "These checks record evidence and do not establish whether the image is real or fake.",
            "Missing metadata or provenance credentials is not proof of manipulation.",
            "A SHA-256 hash identifies exact file bytes but does not prove origin or authorship.",
            "Human review is required for consequential decisions.",
        ],
        "created_at": case["created_at"],
        "report_version": case["report_version"],
    }


@app.get("/api/v1/cases/{case_id}/report", response_class=PlainTextResponse)
def download_case_report(case_id: UUID) -> PlainTextResponse:
    try:
        case = fetch_case(case_id)
    except Exception:
        raise HTTPException(status_code=503, detail="Case storage is temporarily unavailable")

    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")

    metadata = case["metadata_summary"]
    metadata_fields = metadata.get("fields", {})
    limitations = [
        "These checks record evidence and do not establish whether the image is real or fake.",
        "Missing metadata or provenance credentials is not proof of manipulation.",
        "A SHA-256 hash identifies exact file bytes but does not prove origin or authorship.",
        "Human review is required for consequential decisions.",
    ]
    lines = [
        "IMAGE EVIDENCE ASSISTANT REPORT",
        f"Case ID: {case['case_id']}",
        f"Created at: {case['created_at']}",
        f"Status: {case['status']}",
        "Outcome: inconclusive",
        "",
        "FILE FACTS",
        f"Format: {case['file_format']}",
        f"Dimensions: {case['width']} x {case['height']}",
        f"Byte size: {case['file_size_bytes']}",
        f"SHA-256: {case['sha256']}",
        "",
        "METADATA",
        f"Status: {metadata.get('status', 'unavailable')}",
    ]
    lines.extend(f"{key}: {value}" for key, value in metadata_fields.items())
    lines.extend(
        [
            "",
            "PROVENANCE",
            f"Status: {case['provenance_status']}",
            f"Summary: {provenance_summary(case['provenance_status'])}",
            "",
            "LIMITATIONS",
        ]
    )
    lines.extend(f"- {limitation}" for limitation in limitations)
    content = "\n".join(lines) + "\n"
    return PlainTextResponse(
        content=content,
        headers={"Content-Disposition": f'attachment; filename="case-{case_id}.txt"'},
    )


@app.post("/api/v1/cases", status_code=status.HTTP_201_CREATED)
async def create_case_endpoint(file: UploadFile = File(...)) -> dict[str, str]:
    if not file.filename:
        raise HTTPException(status_code=400, detail="An image file is required")

    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty")
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="The uploaded file is too large")

    try:
        with temporary_upload(content) as temporary_path:
            with Image.open(temporary_path) as image:
                image.verify()
                image_format = image.format
            with Image.open(temporary_path) as image:
                width, height = image.size
                metadata_summary = inspect_metadata(image)
            provenance = inspect_provenance(temporary_path)
            file_size_bytes = temporary_path.stat().st_size
            sha256 = hashlib.sha256(temporary_path.read_bytes()).hexdigest()
    except (UnidentifiedImageError, OSError):
        raise HTTPException(status_code=400, detail="The uploaded file is not a valid image")

    if image_format not in SUPPORTED_FORMATS:
        raise HTTPException(status_code=415, detail="Only JPEG and PNG images are supported")

    try:
        case_id = create_case()
        save_file_facts(
            case_id,
            file_format=image_format,
            width=width,
            height=height,
            file_size_bytes=file_size_bytes,
            sha256=sha256,
            metadata_summary=metadata_summary,
            provenance_status=provenance["status"],
        )
    except Exception:
        raise HTTPException(status_code=503, detail="Case storage is temporarily unavailable")

    return {"case_id": str(case_id), "status": "complete"}
