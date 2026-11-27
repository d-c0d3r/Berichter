from io import BytesIO
import json
from typing import Literal

from pypdf import PdfWriter
import dxpdf

from app import models, helpers
from app.collections import ExportReportFileType
from app.utils import docxutil



class ExportUtil:
    def __init__(self, report_files: list[models.ReportFile]):
        self.report_files = report_files

    def __export_as_json(self):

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
            )

            # Add the dictionary with reports to the report files dictionary
            report_files_json[report_file_name] = reports_dict

        # Convert the dictionary to a JSON string and encode it to bytes and return it
        return json.dumps(report_files_json, ensure_ascii=False).encode("utf-8")

    def __export_as_docx(self):
        return docxutil.report_files_to_zip(self.report_files).getvalue()

    def __export_as_pdf(self):

        writer = PdfWriter()
        pdf_buffers = []

        try:
            for report_file in self.report_files:
                docx_bytes = docxutil.fill_docx_and_get_as_bytes(report_file)
                pdf_bytes = dxpdf.convert(docx_bytes) # type: ignore
                pdf_buffer = BytesIO(pdf_bytes)
                pdf_buffers.append(pdf_buffer)
                writer.append(pdf_buffer)

            output = BytesIO()
            writer.write(output)

            return output.getvalue()

        finally:
            writer.close()

            for buffer in pdf_buffers:
                buffer.close()

    def export(self, export_type: ExportReportFileType) -> bytes:

        export_function = getattr(self, f"_ExportUtil__export_as_{export_type}", None)

        if export_function:
            exported_bytes = export_function()

            return exported_bytes

        else:
            raise ValueError("Unkown export format!")
