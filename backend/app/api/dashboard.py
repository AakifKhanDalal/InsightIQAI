from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.models.dataset import Dataset, TrainedModel, AnomalyResult
from app.schemas.dashboard import DashboardStats

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ds_q = db.query(Dataset).filter(Dataset.user_id == current_user.id)
    total_datasets = ds_q.count()
    total_records = db.query(func.coalesce(func.sum(Dataset.row_count), 0)).filter(Dataset.user_id == current_user.id).scalar()
    total_cols = db.query(func.coalesce(func.sum(Dataset.column_count), 0)).filter(Dataset.user_id == current_user.id).scalar()
    models_trained = db.query(TrainedModel).filter(TrainedModel.user_id == current_user.id).count()
    anomalies = db.query(func.coalesce(func.sum(AnomalyResult.anomaly_count), 0)).filter(AnomalyResult.user_id == current_user.id).scalar()

    recent = ds_q.order_by(Dataset.created_at.desc()).limit(5).all()
    activities = [
        {
            "id": str(d.id),
            "title": f"Uploaded {d.name}",
            "detail": f"{d.row_count} rows · {d.column_count} columns",
            "timestamp": d.created_at.isoformat(),
        }
        for d in recent
    ]

    return DashboardStats(
        total_datasets=int(total_datasets),
        total_records_analyzed=int(total_records or 0),
        total_columns_processed=int(total_cols or 0),
        models_trained=int(models_trained),
        detected_anomalies=int(anomalies or 0),
        upload_activity=[{"label": d.name[:12], "value": d.row_count} for d in recent],
        recent_activities=activities or [
            {
                "id": "init",
                "title": "Workspace ready",
                "detail": "Upload a CSV/Excel file or load demo datasets to begin.",
                "timestamp": current_user.created_at.isoformat(),
            }
        ],
    )