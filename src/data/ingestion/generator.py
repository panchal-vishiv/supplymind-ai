from datetime import timedelta
from decimal import Decimal
from uuid import uuid4
from random import randint, choice
from random import choice
from random import uniform

from src.data.models import (
    Order,
    Shipment,
    InventoryItem,
    FinancialTransaction,
)


class DataGenerator:

    @staticmethod
    def generate_shipments(orders: list[Order]) -> list[Shipment]:

        shipments = {}

        shipping_cost = {
            "Standard Class": 20,
            "Second Class": 35,
            "First Class": 50,
            "Same Day": 80,
        }

        for order in orders:

            shipment_key = (
                order.order_id,
                order.ship_mode,
                order.order_date.date()
            )

            if shipment_key in shipments:
                continue

            cost = shipping_cost.get(order.ship_mode, 25)

            shipments[shipment_key] = Shipment(
                shipment_id=str(uuid4()),
                product_id=order.product_id,
                origin_port=choice([
                    "Delhi DC",
                    "Mumbai DC",
                    "Bangalore DC",
                    "Chennai DC",
                ]),
                destination_port=f"{order.city}, {order.country}",
                carrier=order.ship_mode,
                shipment_date=order.order_date,
                expected_delivery=order.order_date + timedelta(days=4),
                actual_delivery=order.order_date + timedelta(days=3),
                quantity=order.quantity,
                weight_kg=Decimal("5.0"),
                freight_cost=Decimal(str(cost)),
                insurance_cost=Decimal(str(round(cost * 0.10, 2))),
                customs_cost=Decimal("0"),
                status="Delivered",
                delay_reason=None,
            )

        return list(shipments.values())

    @staticmethod
    def generate_inventory(orders: list[Order]) -> list[InventoryItem]:

        warehouses = [
            "Delhi",
            "Mumbai",
            "Bangalore",
            "Hyderabad",
            "Chennai",
        ]

        suppliers = [
            "SUP-001",
            "SUP-002",
            "SUP-003",
            "SUP-004",
            "SUP-005",
        ]

        inventory = {}

        for order in orders:

            if order.product_id not in inventory:

                stock = randint(100, 1000)

                reorder = randint(40, 120)

                inventory[order.product_id] = InventoryItem(
                    sku=order.product_id,
                    product_id=order.product_id,
                    product_name=f"Product-{order.product_id}",
                    category=order.category,
                    warehouse_location=choice(warehouses),
                    stock_quantity=stock,
                    reorder_level=reorder,
                    reorder_quantity=reorder * 3,
                    unit_cost=order.cost_price,
                    last_restock_date=order.order_date,
                    lead_time_days=randint(2, 14),
                    supplier_id=choice(suppliers),
                )

        return list(inventory.values())

    @staticmethod
    def generate_financial_transactions(
        orders: list[Order],
    ) -> list[FinancialTransaction]:

        transactions = []

        for order in orders:

            shipping = Decimal(str(round(uniform(8, 35), 2)))
            tax = order.sale_price * Decimal("0.18")

            revenue = FinancialTransaction(
                transaction_id=str(uuid4()),
                transaction_date=order.order_date,
                transaction_type="Revenue",
                category="Sales",
                subcategory=order.category,
                amount=order.sale_price,
                cost_center="Sales",
                business_unit="Retail",
                payment_method="Customer Payment",
                vendor_id="NA",
                notes=order.order_id,
            )

            cogs = FinancialTransaction(
                transaction_id=str(uuid4()),
                transaction_date=order.order_date,
                transaction_type="Expense",
                category="COGS",
                subcategory=order.category,
                amount=order.cost_price,
                cost_center="Finance",
                business_unit="Retail",
                payment_method="Internal",
                vendor_id="SUP-001",
                notes=order.order_id,
            )

            freight = FinancialTransaction(
                transaction_id=str(uuid4()),
                transaction_date=order.order_date,
                transaction_type="Expense",
                category="Shipping",
                subcategory=order.ship_mode,
                amount=shipping,
                cost_center="Logistics",
                business_unit="Retail",
                payment_method="Carrier",
                vendor_id="DHL",
                notes=order.order_id,
            )

            gst = FinancialTransaction(
                transaction_id=str(uuid4()),
                transaction_date=order.order_date,
                transaction_type="Tax",
                category="GST",
                subcategory="18%",
                amount=tax,
                cost_center="Finance",
                business_unit="Retail",
                payment_method="Government",
                vendor_id="GST",
                notes=order.order_id,
            )

            transactions.extend([
                revenue,
                cogs,
                freight,
                gst,
            ])

        return transactions