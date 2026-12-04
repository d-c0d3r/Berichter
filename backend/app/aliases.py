import typing

from app.enums import AbsenceType

MEDIA_TYPES = {
    "json": {"mime_type": "application/json", "extension": "json"},
    "docx_zip": {"mime_type": "application/zip", "extension": "zip"},
    "pdf": {"mime_type": "application/pdf", "extension": "pdf"},
}

ABSENCE_ALIASES = {
    AbsenceType.KRANKHEIT: f"- Abwesend. Grund: {AbsenceType.KRANKHEIT}.",
    AbsenceType.URLAUB: f"- Abwesend. Grund: {AbsenceType.URLAUB}.",
}


ExportReportFileType = typing.Literal["json", "docx_zip", "pdf"]
