from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.database import get_db
from app.models.uploaded_file import UploadedFile
from app.models.transaction import Transaction
from app.models.category import Category
from app.models.user_rule import UserRule
from app.schemas.upload import UploadResponse, DateRange
from app.services import hsbc_parser, rules_engine

router = APIRouter()


@router.post("/statements/upload", response_model=UploadResponse)
async def upload_statement(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported in V0.1")

    file_bytes = await file.read()

    upload_record = UploadedFile(
        file_name=file.filename or "unknown.pdf",
        file_size=len(file_bytes),
        status="processing",
    )
    db.add(upload_record)
    db.commit()
    db.refresh(upload_record)

    try:
        parsed_txns = hsbc_parser.parse_pdf(file_bytes)
    except Exception as exc:
        upload_record.status = "failed"
        upload_record.error_message = str(exc)
        db.commit()
        raise HTTPException(status_code=422, detail=f"Could not parse PDF: {exc}")

    if not parsed_txns:
        upload_record.status = "failed"
        upload_record.error_message = "No transactions found in PDF"
        db.commit()
        raise HTTPException(status_code=422, detail="No transactions found in this PDF")

    user_rules = db.query(UserRule).filter(UserRule.is_active.is_(True)).all()
    categories_map: dict[str, str] = {
        c.name: c.id for c in db.query(Category).all()
    }
    other_id = categories_map.get("Other")  # None if "Other" category missing

    imported = 0
    skipped_duplicate = 0

    try:
        for txn_data in parsed_txns:
            existing = (
                db.query(Transaction)
                .filter(Transaction.transaction_hash == txn_data["hash"])
                .first()
            )
            if existing:
                skipped_duplicate += 1
                continue

            cat_result = rules_engine.categorize(
                txn_data["description"],
                float(txn_data["amount"]),
                user_rules,
            )

            if cat_result["category_id"]:
                category_id = cat_result["category_id"]
            else:
                cat_name = cat_result["category_name"] or "Other"
                category_id = categories_map.get(cat_name) or other_id

            txn = Transaction(
                file_id=upload_record.id,
                transaction_date=txn_data["date"],
                description=txn_data["description"],
                amount=txn_data["amount"],
                transaction_type=txn_data["type"],
                balance=txn_data.get("balance"),
                category_id=category_id if category_id else None,
                confidence_score=cat_result["confidence"],
                transaction_hash=txn_data["hash"],
            )
            db.add(txn)
            imported += 1

        upload_record.status = "processed"
        upload_record.processed_at = datetime.now(timezone.utc)
        db.commit()

    except Exception as exc:
        db.rollback()
        upload_record.status = "failed"
        upload_record.error_message = f"Insert error: {exc}"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Failed to store transactions: {exc}")

    dates = [t["date"] for t in parsed_txns]
    return UploadResponse(
        upload_id=upload_record.id,
        status="processed",
        transactions_imported=imported,
        transactions_skipped_duplicate=skipped_duplicate,
        date_range=DateRange(
            start=min(dates) if dates else None,
            end=max(dates) if dates else None,
        ),
    )


@router.get("/statements/uploads")
def list_uploads(db: Session = Depends(get_db)):
    uploads = db.query(UploadedFile).order_by(UploadedFile.created_at.desc()).all()
    return [
        {
            "id": u.id,
            "file_name": u.file_name,
            "status": u.status,
            "error_message": u.error_message,
            "created_at": u.created_at.isoformat() if u.created_at else None,
            "processed_at": u.processed_at.isoformat() if u.processed_at else None,
        }
        for u in uploads
    ]
