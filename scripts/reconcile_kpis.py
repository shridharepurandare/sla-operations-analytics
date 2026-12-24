"""Automated data quality & KPI reconciliation check for service-ticket exports."""
from pathlib import Path
import pandas as pd

DATA_PATH = Path("data") / "service_tickets_sample.csv"
REQUIRED_COLUMNS = [
    "ticket_id",
    "created_at",
    "region",
    "priority",
    "workflow_stage",
    "sla_target_hours",
    "resolution_hours",
    "sla_breached",
    "is_repeat_ticket",
]

def main() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"{DATA_PATH} not found. Run scripts/generate_sample_data.py first."
        )

    df = pd.read_csv(DATA_PATH)
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Schema drift detected! Missing columns: {missing_cols}")

    null_counts = df.isna().sum()
    dup_ids = df["ticket_id"].duplicated().sum()
    sla_pct = (1 - df["sla_breached"].mean()) * 100
    repeat_pct = df["is_repeat_ticket"].mean() * 100

    print("=== Data Quality Summary ===")
    print(f"Rows validated      : {len(df):,}")
    print(f"Duplicate ticket IDs: {dup_ids}")
    print(f"Total null values   : {int(null_counts.sum())}")
    print(f"Overall SLA met (%) : {sla_pct:.2f}%")
    print(f"Repeat ticket (%)   : {repeat_pct:.2f}%")

    print("\n=== Top Breach Stages ===")
    stage_summary = (
        df.groupby("workflow_stage", as_index=False)
        .agg(total=("ticket_id", "count"), breaches=("sla_breached", "sum"))
    )
    stage_summary["breach_rate_pct"] = (
        stage_summary["breaches"] / stage_summary["total"] * 100
    ).round(2)
    print(stage_summary.sort_values("breaches", ascending=False).to_string(index=False))

if __name__ == "__main__":
    main()
