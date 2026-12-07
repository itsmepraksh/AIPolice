from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4
from datetime import datetime, timezone

from fastapi.testclient import TestClient
from PIL import Image

from app.main import app


client = TestClient(app)


def image_bytes(image_format: str, with_metadata: bool = False) -> bytes:
    buffer = BytesIO()
    image = Image.new("RGB", (2, 2), color="white")
    save_options = {}
    if with_metadata and image_format == "JPEG":
        exif = image.getexif()
        exif[271] = "Test Camera"
        exif[272] = "Test Model"
        exif[274] = 1
        exif[34853] = {1: "N"}
        save_options["exif"] = exif
    image.save(buffer, format=image_format, **save_options)
    return buffer.getvalue()


def test_valid_jpeg_creates_case():
    with (
        patch("app.main.create_case", return_value=uuid4()) as create,
        patch("app.main.save_file_facts") as save_facts,
    ):
        response = client.post(
            "/api/v1/cases",
            files={"file": ("sample.jpg", image_bytes("JPEG"), "image/jpeg")},
        )

    assert response.status_code == 201
    assert response.json()["status"] == "complete"
    create.assert_called_once()
    save_facts.assert_called_once()
    assert save_facts.call_args.kwargs["file_format"] == "JPEG"
    assert save_facts.call_args.kwargs["width"] == 2
    assert save_facts.call_args.kwargs["height"] == 2
    assert save_facts.call_args.kwargs["metadata_summary"]["status"] == "unavailable"
    assert save_facts.call_args.kwargs["provenance_status"] == "absent"


def test_valid_png_creates_case():
    with (
        patch("app.main.create_case", return_value=uuid4()),
        patch("app.main.save_file_facts") as save_facts,
    ):
        response = client.post(
            "/api/v1/cases",
            files={"file": ("sample.png", image_bytes("PNG"), "image/png")},
        )

    assert response.status_code == 201
    assert response.json()["status"] == "complete"
    save_facts.assert_called_once()
    assert save_facts.call_args.kwargs["file_format"] == "PNG"


def test_metadata_summary_allowlists_fields_and_excludes_gps():
    with (
        patch("app.main.create_case", return_value=uuid4()),
        patch("app.main.save_file_facts") as save_facts,
    ):
        response = client.post(
            "/api/v1/cases",
            files={"file": ("metadata.jpg", image_bytes("JPEG", True), "image/jpeg")},
        )

    assert response.status_code == 201
    summary = save_facts.call_args.kwargs["metadata_summary"]
    assert summary["status"] == "available"
    assert summary["fields"]["Make"] == "Test Camera"
    assert summary["fields"]["Model"] == "Test Model"
    assert "GPS" in summary["excluded"]
    assert "GPSInfo" not in summary["fields"]


def test_provenance_marker_is_reported_as_unsupported():
    image = image_bytes("PNG") + b"JUMBF"
    with (
        patch("app.main.create_case", return_value=uuid4()),
        patch("app.main.save_file_facts") as save_facts,
    ):
        response = client.post(
            "/api/v1/cases",
            files={"file": ("credential.png", image, "image/png")},
        )

    assert response.status_code == 201
    assert save_facts.call_args.kwargs["provenance_status"] == "unsupported"


def test_provenance_read_error_is_reported_as_error(tmp_path):
    from app.provenance import inspect_provenance

    assert inspect_provenance(tmp_path / "missing") ["status"] == "error"


def test_sha256_is_stable_for_identical_bytes():
    image = image_bytes("PNG")
    captured_hashes = []
    for _ in range(2):
        with (
            patch("app.main.create_case", return_value=uuid4()),
            patch("app.main.save_file_facts") as save_facts,
        ):
            response = client.post(
                "/api/v1/cases",
                files={"file": ("same.png", image, "image/png")},
            )
        assert response.status_code == 201
        captured_hashes.append(save_facts.call_args.kwargs["sha256"])

    assert captured_hashes[0] == captured_hashes[1]
    assert len(captured_hashes[0]) == 64


def test_temporary_upload_is_removed_after_success(tmp_path, monkeypatch):
    monkeypatch.setenv("TEMP_UPLOAD_DIR", str(tmp_path))
    with (
        patch("app.main.create_case", return_value=uuid4()),
        patch("app.main.save_file_facts"),
    ):
        response = client.post(
            "/api/v1/cases",
            files={"file": ("sample.jpg", image_bytes("JPEG"), "image/jpeg")},
        )

    assert response.status_code == 201
    assert list(Path(tmp_path).iterdir()) == []


def test_temporary_upload_is_removed_when_storage_fails(tmp_path, monkeypatch):
    monkeypatch.setenv("TEMP_UPLOAD_DIR", str(tmp_path))
    with patch("app.main.create_case", side_effect=RuntimeError("database unavailable")):
        response = client.post(
            "/api/v1/cases",
            files={"file": ("sample.png", image_bytes("PNG"), "image/png")},
        )

    assert response.status_code == 503
    assert list(Path(tmp_path).iterdir()) == []


def test_invalid_file_content_is_rejected():
    response = client.post(
        "/api/v1/cases",
        files={"file": ("sample.jpg", b"not an image", "image/jpeg")},
    )

    assert response.status_code == 400
    assert "valid image" in response.json()["detail"]


def test_unsupported_image_format_is_rejected():
    # A valid GIF header exercises content-based format detection.
    gif = b"GIF89a" + b"\x01\x00\x01\x00\x80\x00\x00" + b"\x00\x00\x00\xff\xff\xff" + b"!\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
    response = client.post(
        "/api/v1/cases",
        files={"file": ("sample.jpg", gif, "image/jpeg")},
    )

    assert response.status_code == 415


def test_oversized_upload_is_rejected():
    with patch("app.main.MAX_UPLOAD_BYTES", 4):
        response = client.post(
            "/api/v1/cases",
            files={"file": ("sample.jpg", b"12345", "image/jpeg")},
        )

    assert response.status_code == 413


def test_case_report_is_cautious_and_inconclusive():
    case_id = uuid4()
    stored_case = {
        "case_id": str(case_id),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "complete",
        "file_format": "PNG",
        "width": 2,
        "height": 2,
        "file_size_bytes": 80,
        "sha256": "a" * 64,
        "metadata_summary": {"status": "unavailable", "fields": {}},
        "provenance_status": "absent",
        "report_version": "1",
    }
    with patch("app.main.fetch_case", return_value=stored_case):
        response = client.get(f"/api/v1/cases/{case_id}")

    body = response.json()
    assert response.status_code == 200
    assert body["outcome"] == "inconclusive"
    assert body["file_facts"]["sha256"] == "a" * 64
    assert body["provenance"]["status"] == "absent"
    assert "real" not in body
    assert "fake" not in body
    assert body["limitations"]


def test_missing_case_returns_not_found():
    with patch("app.main.fetch_case", return_value=None):
        response = client.get(f"/api/v1/cases/{uuid4()}")

    assert response.status_code == 404


def test_case_storage_error_is_hidden():
    with patch("app.main.fetch_case", side_effect=RuntimeError("secret db detail")):
        response = client.get(f"/api/v1/cases/{uuid4()}")

    assert response.status_code == 503
    assert "secret" not in response.text


def test_renamed_png_is_validated_by_content():
    with (
        patch("app.main.create_case", return_value=uuid4()),
        patch("app.main.save_file_facts") as save_facts,
    ):
        response = client.post(
            "/api/v1/cases",
            files={"file": ("looks-like-jpeg.jpg", image_bytes("PNG"), "image/jpeg")},
        )

    assert response.status_code == 201
    assert save_facts.call_args.kwargs["file_format"] == "PNG"


def test_health_hides_database_failure():
    with patch("app.main.check_database", side_effect=RuntimeError("password=secret")):
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "degraded",
        "service": "image-evidence-api",
        "dependencies": {"database": "unavailable"},
    }
    assert "secret" not in response.text


def test_invalid_case_id_is_rejected_without_database_access():
    with patch("app.main.fetch_case") as fetch:
        response = client.get("/api/v1/cases/not-a-uuid")

    assert response.status_code == 422
    fetch.assert_not_called()


def test_all_provenance_statuses_have_cautious_summaries():
    from app.main import provenance_summary

    for provenance_status in ("valid", "invalid", "absent", "unsupported", "error"):
        summary = provenance_summary(provenance_status)
        assert summary
        assert "definitive" not in summary.lower()


def test_download_report_uses_existing_fields_and_attachment_header():
    case_id = uuid4()
    stored_case = {
        "case_id": str(case_id),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "complete",
        "file_format": "PNG",
        "width": 2,
        "height": 2,
        "file_size_bytes": 80,
        "sha256": "b" * 64,
        "metadata_summary": {"status": "unavailable", "fields": {}},
        "provenance_status": "absent",
        "report_version": "1",
    }
    with patch("app.main.fetch_case", return_value=stored_case):
        response = client.get(f"/api/v1/cases/{case_id}/report")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    assert response.headers["content-disposition"] == f'attachment; filename="case-{case_id}.txt"'
    assert "Outcome: inconclusive" in response.text
    assert "SHA-256: " + "b" * 64 in response.text
    assert "real or fake" in response.text
    assert "image_path" not in response.text
