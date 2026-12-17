import pandas as pd
import numpy as np
from app.core.config import settings

try:
    from groq import Groq
except Exception:
    Groq = None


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


def ask_groq_about_dataset(df: pd.DataFrame, question: str) -> str:
    verified = build_verified_context(df)
    if (
        not settings.GROQ_API_KEY
        or settings.GROQ_API_KEY == "gsk_your_actual_groq_api_key_here"
        or not Groq
    ):
        return (
            "Groq API key is not configured yet in backend/.env. "
            "Here are the verified Pandas statistics from your dataset:\n\n" + verified
        )

    try:
        client = Groq(api_key=settings.GROQ_API_KEY)
        chat_completion = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are InsightIQ AI, a senior business analyst. Answer the user's question "
                        "using ONLY the verified Pandas summary statistics provided. "
                        "Do not invent numbers that are not present in the context."
                    ),
                },
                {
                    "role": "user",
                    "content": f"VERIFIED DATA CONTEXT:\n{verified}\n\nUSER QUESTION: {question}",
                },
            ],
            temperature=0.2,
            max_tokens=1024,
        )
        return chat_completion.choices[0].message.content
    except Exception as exc:
        return f"Groq request failed ({exc}). Verified summary:\n\n{verified}"