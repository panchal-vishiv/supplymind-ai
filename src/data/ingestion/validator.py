from src.data.models import (
    Order,
    Shipment,
    InventoryItem,
    FinancialTransaction,
)


class DataValidator:

    @staticmethod
    def validate_orders(orders: list[Order]) -> list[Order]:

        return [
            o
            for o in orders
            if o.quantity > 0
            and o.sale_price >= 0
            and o.product_id
            and o.order_id
        ]

    @staticmethod
    def validate_shipments(
        shipments: list[Shipment],
    ) -> list[Shipment]:

        return [
            s
            for s in shipments
            if s.quantity > 0
            and s.shipment_id
        ]

    @staticmethod
    def validate_inventory(
        inventory: list[InventoryItem],
    ) -> list[InventoryItem]:

        return [
            i
            for i in inventory
            if i.stock_quantity >= 0
        ]

    @staticmethod
    def validate_transactions(
        transactions: list[FinancialTransaction],
    ) -> list[FinancialTransaction]:

        return [
            t
            for t in transactions
            if t.amount >= 0
        ]