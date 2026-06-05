import csv, io
from typing import Any
from ..models.lead import Lead


XLSX_HEADERS = [
    "Business Name", "Industry", "Country", "City", "Website",
    "Website Status", "Website Score", "Opportunity Score",
    "Public Email", "Public Phone", "Notes", "Status", "Source",
]


def lead_to_row(lead: Lead) -> list[Any]:
    return [
        lead.business_name,
        lead.industry,
        lead.country or "",
        lead.city or "",
        lead.website or "",
        lead.website_status or "",
        lead.website_score or 0,
        lead.opportunity_score or 0,
        lead.public_email or "",
        lead.public_phone or "",
        lead.notes or "",
        lead.status,
        lead.source,
    ]


def generate_csv(leads: list[Lead]) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(XLSX_HEADERS)
    for lead in leads:
        writer.writerow(lead_to_row(lead))
    return output.getvalue()


def generate_xlsx(leads: list[Lead]) -> bytes:
    try:
        from openpyxl import Workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "Leads"
        ws.append(XLSX_HEADERS)
        for lead in leads:
            ws.append(lead_to_row(lead))
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()
    except ImportError:
        raise RuntimeError("openpyxl not installed")
