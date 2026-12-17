from pydantic import BaseModel
from typing import List


class ActivityPoint(BaseModel):
    label: str
    value: int


class DashboardStats(BaseModel):
    total_datasets: int
    total_records_analyzed: int
    total_columns_processed: int
    models_trained: int
    detected_anomalies: int
    upload_activity: List[ActivityPoint]
    recent_activities: List[dict]