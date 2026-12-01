from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "sales.csv"
CLEAN_PATH = ROOT / "data" / "sales_clean.csv"

REQUIRED_COLUMNS = {"order_id", "order_date", "customer_id", "category", "city", "status", "quantity", "unit_price"}

def load_sales(path=RAW_PATH):
    """Read raw CSV, normalize it, save a clean ; separated CSV and return it."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {path}")
    df = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError("Colunas ausentes no CSV: " + ", ".join(sorted(missing)))

    df = df.copy()
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce", dayfirst=True)
    df["status"] = df["status"].astype(str).str.strip().str.lower()
    status_map = {
        "concluído": "completed", "concluido": "completed", "completed": "completed",
        "entregue": "completed", "cancelado": "cancelled", "cancelada": "cancelled",
        "cancelled": "cancelled", "canceled": "cancelled", "pendente": "pending",
        "pending": "pending"
    }
    df["status"] = df["status"].map(lambda x: status_map.get(x, x))
    df["category"] = df["category"].fillna("Sem categoria").astype(str).str.strip()
    df["city"] = df["city"].fillna("Não informada").astype(str).str.strip()
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(0)
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce").fillna(0)
    df = df.dropna(subset=["order_id", "order_date", "customer_id"])
    df = df.drop_duplicates(subset=["order_id"], keep="last")
    df["revenue"] = df["quantity"] * df["unit_price"]
    df["customer_id"] = df["customer_id"].astype(str)
    df.to_csv(CLEAN_PATH, sep=";", decimal=",", index=False, date_format="%Y-%m-%d")
    return pd.read_csv(CLEAN_PATH, sep=";", decimal=",", parse_dates=["order_date"])
