from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.dashboard import DashboardResponse
from app.services.dashboard_service import get_monthly_dashboard

router = APIRouter()


@router.get("/dashboard/monthly", response_model=DashboardResponse)
def monthly_dashboard(
    month: str = Query(..., description="YYYY-MM format", pattern=r"^\d{4}-\d{2}$"),
    db: Session = Depends(get_db),
):
    try:
        data = get_monthly_dashboard(db, month)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid month: {exc}")
    except Exception as exc:
        # Log internally; don't expose DB internals to client
        raise HTTPException(status_code=500, detail="Internal server error")
    return data
