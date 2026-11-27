import typing


MEDIA_TYPES = {
    "json": {
        "mime_type": "application/json",
        "extension": "json"
    },
    "docx": {
        "mime_type": "application/zip",
        "extension": "zip"
    },
    "pdf": {
        "mime_type": "application/pdf",
        "extension": "pdf"
    }
}


ExportReportFileType = typing.Literal["json", "docx", "pdf"]
