import io
import csv
from openpyxl import Workbook
from fastapi.responses import StreamingResponse

def export_to_csv(data: list[dict], filename: str = "export.csv") -> StreamingResponse:
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=data[0].keys() if data else [])
    writer.writeheader()
    writer.writerows(data)
    stream.seek(0)
    return StreamingResponse(iter([stream.read()]), media_type="text/csv", headers={"Content-Disposition": f"attachment; filename={filename}"})

def export_to_excel(data: list[dict], filename: str = "export.xlsx") -> StreamingResponse:
    wb = Workbook()
    ws = wb.active
    if data:
        ws.append(list(data[0].keys()))
        for row in data:
            ws.append(list(row.values()))
    stream = io.BytesIO()
    wb.save(stream)
    stream.seek(0)
    return StreamingResponse(iter([stream.read()]), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": f"attachment; filename={filename}"})