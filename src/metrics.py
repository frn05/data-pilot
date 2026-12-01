import pandas as pd

def _completed(df):
    return df[df["status"] == "completed"].copy()

def get_summary(df):
    done = _completed(df)
    revenue = float(done["revenue"].sum())
    orders = int(done["order_id"].nunique())
    customers = int(done["customer_id"].nunique())
    return {
        "revenue": revenue,
        "orders": orders,
        "average_ticket": revenue / orders if orders else 0.0,
        "unique_customers": customers,
    }

def get_monthly_revenue(df):
    done = _completed(df)
    if done.empty:
        return pd.DataFrame(columns=["month", "revenue"])
    result = done.assign(month=done["order_date"].dt.to_period("M").astype(str))
    return result.groupby("month", as_index=False)["revenue"].sum().sort_values("month")

def get_revenue_by_city(df, limit=5):
    return (_completed(df).groupby("city", as_index=False)["revenue"].sum()
            .sort_values("revenue", ascending=False).head(limit))

def get_revenue_per_customer(df):
    summary = get_summary(df)
    return summary["revenue"] / summary["unique_customers"] if summary["unique_customers"] else 0.0

def get_cancellation_rate(df):
    total = int(df["order_id"].nunique())
    cancelled = int(df.loc[df["status"] == "cancelled", "order_id"].nunique())
    return (cancelled / total * 100) if total else 0.0

def get_revenue_for_period(df, start_date, end_date):
    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)
    subset = df[(df["order_date"] >= start) & (df["order_date"] <= end)]
    return get_summary(subset)
