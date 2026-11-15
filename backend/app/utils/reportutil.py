import io
import json
from typing import Literal

from app import models, helpers
from app.collections import ExportReportFileType


class ExportUtil:
    def __init__(self, report_files: list[models.ReportFile]):
        self.report_files = report_files

    def __export_as_json(self, report_files_json):

        # Convert the dictionary to a JSON string and encode it to bytes and return it
        return json.dumps(report_files_json, ensure_ascii=False).encode("utf-8")

        return buffer.getvalue()

    def __export_as_docx(self, buffer, report_files_json):
        pass

    def __export_as_pdf(self, buffer, report_files_json):
        pass

    def export(self, export_type: ExportReportFileType) -> bytes:

        # Create a bytes object to store and return json
        buffer = io.BytesIO()

        # Temporarily store the json in a dictionary
        report_files_json = {}

        # Fill the dictionary with report files
        for report_file in self.report_files:

            # Build the report file name
            report_file_name = helpers.build_report_file_name(
                report_file_number=report_file.id,
                target_date=report_file.week_start
            )

            # Get the dictionary with reports from the report file
            reports_dict = helpers.get_dictionary_with_reports_from_report_file(
                report_file=report_file,
                fill_empty=False
            )

            # Add the dictionary with reports to the report files dictionary
            report_files_json[report_file_name] = reports_dict


        export_function = getattr(self, f"__export_as_{export_type}", None)

        if export_function:
            exported_bytes = export_function(buffer, report_files_json)

            return exported_bytes

        else:
            raise ValueError("Unkown export format!")