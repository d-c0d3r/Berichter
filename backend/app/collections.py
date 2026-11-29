import typing

MEDIA_TYPES = {
    "json": {"mime_type": "application/json", "extension": "json"},
    "docx_zip": {"mime_type": "application/zip", "extension": "zip"},
    "pdf": {"mime_type": "application/pdf", "extension": "pdf"},
}


ExportReportFileType = typing.Literal["json", "docx_zip", "pdf"]
