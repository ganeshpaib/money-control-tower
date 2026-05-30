from pydantic import BaseModel
from datetime import date


class DateRange(BaseModel):
    start: date | None
    end: date | None


class UploadResponse(BaseModel):
    upload_id: str
    status: str
    transactions_imported: int
    transactions_skipped_duplicate: int
    date_range: DateRange
