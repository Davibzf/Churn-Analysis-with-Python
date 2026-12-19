"""Generate descriptive churn metrics from the bundled customer dataset."""
import argparse
from pathlib import Path
import pandas as pd

DEFAULT_DATA = Path(__file__).resolve().parent / "data" / "customer_churn_data.csv"
SEGMENTS = ["assinatura", "duracao_contrato"]
REQUIRED = {"cancelou", "CustomerID", *SEGMENTS}

def summarize(path):
    data = pd.read_csv(path)
    missing = REQUIRED.difference(data.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    data = data.dropna(subset=["cancelou"]).copy()
    data["cancelou"] = pd.to_numeric(data["cancelou"], errors="raise")
    if data.empty or not data["cancelou"].isin([0, 1]).all():
        raise ValueError("Expected a nonempty binary churn column (0/1).")
    print(f"Customers/records: {len(data):,}")
    print(f"Duplicate customer identifiers: {data['CustomerID'].duplicated().sum()}")
    print(f"Overall churn: {data['cancelou'].mean():.2%}")
    for segment in SEGMENTS:
        report = data.groupby(segment, dropna=False)["cancelou"].agg(records="size", cancellations="sum", churn_rate="mean")
        report["churn_rate"] = report["churn_rate"].map("{:.2%}".format)
        print(f"\nChurn by {segment}\n{report.to_string()}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATA)
    summarize(parser.parse_args().dataset)
