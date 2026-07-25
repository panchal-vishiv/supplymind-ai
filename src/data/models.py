from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field


# ===========================
# Business Models
# ===========================

class Order(BaseModel):
    order_id: str
    order_date: datetime
    ship_mode: str
    segment: str
    country: str
    city: str
    state: str
    postal_code: str
    region: str
    category: str
    sub_category: str
    product_id: str
    cost_price: Decimal
    list_price: Decimal
    quantity: int
    discount_percent: Decimal
    discount: Decimal
    sale_price: Decimal
    profit: Decimal
    is_returned: bool = False


class Shipment(BaseModel):
    shipment_id: str
    product_id: str
    origin_port: str
    destination_port: str
    carrier: str
    shipment_date: datetime
    expected_delivery: datetime
    actual_delivery: datetime | None = None
    quantity: int
    weight_kg: Decimal
    freight_cost: Decimal
    insurance_cost: Decimal
    customs_cost: Decimal
    status: str
    delay_reason: str | None = None


class InventoryItem(BaseModel):
    sku: str
    product_id: str
    product_name: str
    category: str
    warehouse_location: str
    stock_quantity: int
    reorder_level: int
    reorder_quantity: int
    unit_cost: Decimal
    last_restock_date: datetime | None = None
    lead_time_days: int
    supplier_id: str


class FinancialTransaction(BaseModel):
    transaction_id: str
    transaction_date: datetime
    transaction_type: str
    category: str
    subcategory: str
    amount: Decimal
    currency: str = "USD"
    cost_center: str
    business_unit: str
    payment_method: str
    vendor_id: str
    notes: str | None = None


# ===========================
# Agent Output Models
# ===========================

class AgentResult(BaseModel):
    agent_name: str
    query: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    success: bool = True
    error: str | None = None

    insights: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    metrics: dict[str, Any] = Field(default_factory=dict)

    execution_time_ms: float | None = None