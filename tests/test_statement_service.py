from statement_service import WorkOrder, eligible_orders


def test_statement_includes_dispatched_orders_with_follow_up() -> None:
    orders = [
        WorkOrder("ready", "2026-10-01", "Visit", 10, "dispatched", "Call patient", 2),
        WorkOrder("scheduled", "2026-10-02", "Visit", 20, "scheduled", "Call patient", 1),
        WorkOrder("no-follow-up", "2026-10-03", "Visit", 30, "dispatched", "", 0),
    ]

    assert [order.work_order_id for order in eligible_orders(orders)] == ["ready"]
