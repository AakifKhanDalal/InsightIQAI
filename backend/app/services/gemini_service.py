import pandas as pd
import numpy as np
from app.core.config import settings

try:
    import google.generativeai as genai
except Exception:
    genai = None


def build_verified_context(df: pd.DataFrame) -> str:
    rows, cols = df.shape
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = [c for c in df.columns if c not in num_cols]
    lines = [
        f"Rows: {rows}, Columns: {cols}",
        f"Numeric columns: {num_cols}",
        f"Categorical columns: {cat_cols}",
    ]
    if num_cols:
        desc = df[num_cols].describe().round(2).to_dict()
        lines.append(f"Numeric summary stats (verified Pandas output): {desc}")
    for c in cat_cols[:4]:
        vc = df[c].astype(str).value_counts().head(5).to_dict()
        lines.append(f"Top values for {c}: {vc}")
    return "\n".join(lines)


def ask_gemini_about_dataset(df: pd.DataFrame, question: str) -> str:
    verified = build_verified_context(df)
    if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY == "your_gemini_api_key_here" or not genai:
        return (
            "Gemini API key is not configured yet in backend/.env. "
            "Here are the verified Pandas statistics from your dataset:\n\n" + verified
        )

    try:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel("gemini-1.5-flash")
        prompt = (
            "You are InsightIQ AI, a senior business analyst. Answer the user's question using ONLY "
            "the verified Pandas summary statistics below. Do not invent numbers that are not present.\n\n"
            f"VERIFIED DATA CONTEXT:\n{verified}\n\n"
            f"USER QUESTION: {question}"
        )
        resp = model.generate_content(prompt)
        return resp.text
    except Exception as exc:
        return f"Gemini request failed ({exc}). Verified summary:\n\n{verified}"