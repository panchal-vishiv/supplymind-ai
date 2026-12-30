"""Derive financial facts from approved aggregate rows."""


def sales_report(rows):
    if not rows or not all(
        isinstance(row, dict) and {"month", "orders", "revenue", "profit"} <= row.keys()
        for row in rows
    ):
        return None
    total = sum(r["revenue"] for r in rows)
    orders = sum(r["orders"] for r in rows)
    profit = sum(r["profit"] for r in rows)
    peak = max(rows, key=lambda r: r["revenue"])
    low = min(rows, key=lambda r: r["revenue"])
    return {
        "executive_summary": f"From {rows[0]['month']} through {rows[-1]['month']}, sales totaled ${total:,.2f} across {orders:,} monthly orders.",
        "key_findings": [
            f"Average order value: ${total / orders:,.2f}" if orders else "No orders",
            f"Profit: ${profit:,.2f}",
        ],
        "business_insights": [
            f"Highest revenue: {peak['month']} (${peak['revenue']:,.2f})",
            f"Lowest revenue: {low['month']} (${low['revenue']:,.2f})",
        ],
        "recommendations": [
            "Compare product mix and order volume in the highest and lowest months."
        ],
        "risks": [
            "Boundary months may be incomplete. Monthly counts assume each order belongs to one month."
        ],
    }
