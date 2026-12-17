import shutil
from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.models.dataset import Dataset, DataQualityReport, TrainedModel, AnomalyResult, AIConversation
from app.services.dataset_service import UPLOAD_DIR, extract_metadata, generate_sample_datasets, load_dataframe, sanitize_records
from app.services.profiling_service import profile_dataframe
from app.services.eda_service import build_eda_summary
from app.services.ml_service import train_automl
from app.services.anomaly_service import detect_anomalies
from app.services.gemini_service import ask_gemini_about_dataset
from app.services.groq_service import ask_groq_about_dataset
from app.services.report_service import generate_pdf_report

router = APIRouter(prefix="/datasets", tags=["Datasets & Analytics"])
ALLOWED_EXTS = {".csv", ".xlsx", ".xls"}


def _get_user_dataset(dataset_id: int, user: User, db: Session) -> Dataset:
    ds = db.query(Dataset).filter(Dataset.id == dataset_id, Dataset.user_id == user.id).first()
    if not ds:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    return ds


@router.get("")
def list_datasets(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(Dataset).filter(Dataset.user_id == current_user.id).order_by(Dataset.created_at.desc()).all()
    return items


@router.post("/upload")
def upload_dataset(
    file: UploadFile = File(...),
    name: str = Form(""),
    description: str = Form(""),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTS:
        raise HTTPException(status_code=400, detail="Only CSV, XLSX, and XLS files are allowed.")

    dest = UPLOAD_DIR / f"u{current_user.id}_{file.filename}"
    with dest.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    df = load_dataframe(str(dest))
    meta = extract_metadata(df)
    ds = Dataset(
        user_id=current_user.id,
        name=name.strip() or Path(file.filename).stem,
        description=description.strip(),
        file_name=file.filename,
        file_path=str(dest),
        file_type=ext.lstrip("."),
        file_size_bytes=dest.stat().st_size,
        row_count=int(len(df)),
        column_count=int(len(df.columns)),
        metadata_json=meta,
    )
    db.add(ds)
    db.commit()
    db.refresh(ds)
    return ds


@router.post("/samples/load")
def load_samples(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    created = []
    for item in generate_sample_datasets(current_user.id):
        ds = Dataset(user_id=current_user.id, **item)
        db.add(ds)
        created.append(ds)
    db.commit()
    return {"loaded": len(created)}


@router.get("/{dataset_id}/preview")
def preview_dataset(dataset_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ds = _get_user_dataset(dataset_id, current_user, db)
    df = load_dataframe(ds.file_path)
    return {"dataset": ds, "columns": df.columns.tolist(), "rows": sanitize_records(df, limit=30)}


@router.delete("/{dataset_id}")
def delete_dataset(dataset_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ds = _get_user_dataset(dataset_id, current_user, db)
    Path(ds.file_path).unlink(missing_ok=True)
    db.delete(ds)
    db.commit()
    return {"deleted": True}


@router.post("/{dataset_id}/profile")
def run_profiling(dataset_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ds = _get_user_dataset(dataset_id, current_user, db)
    df = load_dataframe(ds.file_path)
    profile = profile_dataframe(df)
    report = DataQualityReport(
        dataset_id=ds.id,
        user_id=current_user.id,
        quality_score=profile["quality_score"],
        report_json=profile,
    )
    db.add(report)
    db.commit()
    return profile


@router.get("/{dataset_id}/eda")
def get_eda(
    dataset_id: int,
    x_col: str | None = None,
    y_col: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ds = _get_user_dataset(dataset_id, current_user, db)
    df = load_dataframe(ds.file_path)
    return build_eda_summary(df, x_col=x_col, y_col=y_col)


@router.post("/{dataset_id}/ml/train")
def run_automl(
    dataset_id: int,
    payload: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ds = _get_user_dataset(dataset_id, current_user, db)
    target = payload.get("target_column")
    if not target:
        raise HTTPException(status_code=400, detail="target_column is required.")
    df = load_dataframe(ds.file_path)
    results = train_automl(
        df=df,
        target_column=target,
        feature_columns=payload.get("feature_columns"),
        problem_type=payload.get("problem_type"),
        user_id=current_user.id,
        dataset_id=ds.id,
    )
    saved = []
    for r in results:
        m = TrainedModel(dataset_id=ds.id, user_id=current_user.id, **r)
        db.add(m)
        saved.append(m)
    db.commit()
    for m in saved:
        db.refresh(m)
    return saved


@router.get("/{dataset_id}/ml/models")
def list_models(dataset_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _get_user_dataset(dataset_id, current_user, db)
    return db.query(TrainedModel).filter(TrainedModel.dataset_id == dataset_id, TrainedModel.user_id == current_user.id).order_by(TrainedModel.created_at.desc()).all()


@router.post("/{dataset_id}/anomalies")
def run_anomaly_detection(
    dataset_id: int,
    contamination: float = 0.05,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ds = _get_user_dataset(dataset_id, current_user, db)
    df = load_dataframe(ds.file_path)
    res = detect_anomalies(df, contamination=contamination)
    rec = AnomalyResult(
        dataset_id=ds.id,
        user_id=current_user.id,
        total_records=res["total_records"],
        anomaly_count=res["anomaly_count"],
        anomaly_percentage=res["anomaly_percentage"],
        features_used=res["features_used"],
        results_json=res,
    )
    db.add(rec)
    db.commit()
    return res


@router.post("/{dataset_id}/ai/ask")
def ask_ai(
    dataset_id: int,
    payload: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ds = _get_user_dataset(dataset_id, current_user, db)
    question = (payload.get("question") or "").strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question is required.")
    df = load_dataframe(ds.file_path)
    answer = ask_groq_about_dataset(df, question)
    db.add(AIConversation(dataset_id=ds.id, user_id=current_user.id, role="user", content=question))
    db.add(AIConversation(dataset_id=ds.id, user_id=current_user.id, role="assistant", content=answer))
    db.commit()
    return {"question": question, "answer": answer}


@router.get("/{dataset_id}/report/pdf")
def download_pdf_report(dataset_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ds = _get_user_dataset(dataset_id, current_user, db)
    df = load_dataframe(ds.file_path)
    quality = profile_dataframe(df)
    models = db.query(TrainedModel).filter(TrainedModel.dataset_id == ds.id).all()
    model_dicts = [{"algorithm": m.algorithm, "problem_type": m.problem_type, "metrics": m.metrics_json} for m in models]
    anom = db.query(AnomalyResult).filter(AnomalyResult.dataset_id == ds.id).order_by(AnomalyResult.created_at.desc()).first()
    anom_dict = anom.results_json if anom else None
    path = generate_pdf_report(ds.name, quality, model_dicts, anom_dict)
    return FileResponse(path, filename=Path(path).name, media_type="application/pdf")