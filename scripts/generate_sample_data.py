"""Generate reproducible synthetic service-ticket data for SLA analytics."""
from pathlib import Path
import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)
N_ROWS = 5000

def main() -> None:
    regions = ["EMEA", "APAC", "NA"]
    priorities = ["P1", "P2", "P3", "P4"]
    stages = ["Triage", "L1 Support", "L2 Engineering", "Vendor Escalation", "QA Verification"]
    sla_targets = {"P1": 4.0, "P2": 8.0, "P3": 24.0, "P4": 48.0}

    months = pd.date_range("2025-01-01", "2025-12-01", freq="MS")
    created_dates = RNG.choice(months, size=N_ROWS) + pd.to_timedelta(
        RNG.integers(0, 27, size=N_ROWS), unit="D"
    )
    priority = RNG.choice(priorities, size=N_ROWS, p=[0.1, 0.25, 0.4, 0.25])
    region = RNG.choice(regions, size=N_ROWS, p=[0.4, 0.35, 0.25])
    stage = RNG.choice(stages, size=N_ROWS, p=[0.15, 0.35, 0.25, 0.15, 0.1])

    month_num = pd.Series(created_dates).dt.month.to_numpy()
    improvement_factor = 1.0 - (month_num - 1) * 0.03
    base_hours = np.array([sla_targets[p] for p in priority]) * RNG.lognormal(
        mean=-0.55, sigma=0.52, size=N_ROWS
    ) * improvement_factor

    stage_penalty = np.where(np.isin(stage, ["L2 Engineering", "Vendor Escalation"]), 1.32, 1.0)
    res_hours = np.round(base_hours * stage_penalty, 2)
    sla_target = np.array([sla_targets[p] for p in priority])
    breached = (res_hours > sla_target).astype(int)
    repeat_ticket = RNG.binomial(1, p=np.where(breached == 1, 0.32, 0.12))

    df = pd.DataFrame({
        "ticket_id": [f"INC-{100000 + i}" for i in range(N_ROWS)],
        "created_at": pd.to_datetime(created_dates).strftime("%Y-%m-%d"),
        "region": region,
        "priority": priority,
        "workflow_stage": stage,
        "sla_target_hours": sla_target,
        "resolution_hours": res_hours,
        "sla_breached": breached,
        "is_repeat_ticket": repeat_ticket,
    })

    out_path = Path("data") / "service_tickets_sample.csv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    print(f"Saved {len(df):,} synthetic rows to {out_path}")
    print(f"Overall SLA compliance: {(1 - df['sla_breached'].mean()) * 100:.2f}%")

if __name__ == "__main__":
    main()
