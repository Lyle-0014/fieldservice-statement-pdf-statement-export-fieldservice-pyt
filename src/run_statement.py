"""Runnable statement export example."""

import json

from statement_service import WorkOrder, export_statement, load_client


def main() -> None:
    orders = [
        WorkOrder("WO-1042", "2026-10-21", "Preventive visit", 240.0, "dispatched", "Send care-team summary", 3),
        WorkOrder("WO-1043", "2026-10-22", "Filter replacement", 85.0, "scheduled", "", 1),
    ]
    print(json.dumps(export_statement("acct-42", "2026-10", orders, load_client()), indent=2))


if __name__ == "__main__":
    main()
