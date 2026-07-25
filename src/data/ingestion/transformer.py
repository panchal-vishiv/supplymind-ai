from decimal import Decimal

import pandas as pd

from src.data.models import Order


class DataTransformer:

    @staticmethod
    def transform_orders(df: pd.DataFrame) -> list[Order]:

        orders = []

        for _, row in df.iterrows():

            try:
                order = Order(
                    order_id=str(row["Order Id"]),
                    order_date=pd.to_datetime(row["order date (DateOrders)"]),
                    ship_mode=row["Shipping Mode"],
                    segment=row["Customer Segment"],
                    country=row["Customer Country"],
                    city=row["Customer City"],
                    state=row["Customer State"],
                    postal_code=str(row["Customer Zipcode"]),
                    region=row["Order Region"],
                    category=row["Category Name"],
                    sub_category=row["Department Name"],
                    product_id=str(row["Product Card Id"]),
                    cost_price=Decimal(str(row["Product Price"])) * Decimal("0.75"),
                    list_price=Decimal(str(row["Product Price"])),
                    quantity=int(row["Order Item Quantity"]),
                    discount_percent=Decimal(str(row["Order Item Discount Rate"])) * 100,
                    discount=Decimal(str(row["Order Item Discount"])),
                    sale_price=Decimal(str(row["Order Item Total"])),
                    profit=Decimal(str(row["Order Profit Per Order"])),
                    is_returned=row["Order Status"] in [
                        "CANCELED",
                        "SUSPECTED_FRAUD"
                    ]
                )

                orders.append(order)

            except Exception:
                continue

        return orders