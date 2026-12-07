from typing import Any

from PIL import ExifTags, Image


ALLOWED_TAGS = {"Make", "Model", "Software", "Orientation"}


def inspect_metadata(image: Image.Image) -> dict[str, Any]:
    """Return a minimal metadata summary without GPS or unrestricted EXIF."""
    fields: dict[str, str | int] = {}
    try:
        exif = image.getexif()
        for tag_id, value in exif.items():
            tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
            if tag_name not in ALLOWED_TAGS:
                continue
            if isinstance(value, (str, int)):
                fields[tag_name] = value
            else:
                fields[tag_name] = str(value)
    except (AttributeError, ValueError, TypeError):
        fields = {}

    return {
        "status": "available" if fields else "unavailable",
        "fields": fields,
        "excluded": ["GPS"],
    }
