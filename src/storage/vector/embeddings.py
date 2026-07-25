"""
Embedding generation for semantic search in OmniSupply platform.
Uses Sentence Transformers (local model) instead of OpenAI.
"""

import logging
from typing import List

from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Generate embeddings using Sentence Transformers"""

    def __init__(
        self,
        model: str = "all-MiniLM-L6-v2",
    ):
        self.model_name = model
        self.model = SentenceTransformer(model)
        self.dimension = self.model.get_embedding_dimension()

        logger.info(
            f"Initialized embedding model: {model} ({self.dimension} dimensions)"
        )

    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text"""

        if not text or not text.strip():
            return [0.0] * self.dimension

        embedding = self.model.encode(
            text,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )

        return embedding.tolist()

    def embed_batch(
        self,
        texts: List[str],
        batch_size: int = 64,
    ) -> List[List[float]]:
        """Generate embeddings for multiple texts"""

        if not texts:
            return []

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            batch_size=batch_size,
            show_progress_bar=True,
        )

        return embeddings.tolist()


class DocumentPreprocessor:
    """Prepare documents for embedding"""

    @staticmethod
    def create_order_document(order: dict) -> str:
        return f"""
        Order {order.get('order_id')} in {order.get('category')} category.
        Customer segment: {order.get('segment')}.
        Location: {order.get('city')}, {order.get('state')}, {order.get('region')}.
        Product: {order.get('product_id')} ({order.get('sub_category')}).
        Sale price: ${order.get('sale_price')}, Profit: ${order.get('profit')}.
        Discount: {order.get('discount_percent')}%.
        Shipped via {order.get('ship_mode')}.
        {"Returned" if order.get('is_returned') else "Not returned"}.
        """

    @staticmethod
    def create_shipment_document(shipment: dict) -> str:
        return f"""
        Shipment {shipment.get('shipment_id')} via {shipment.get('carrier')}.
        Route: {shipment.get('origin_port')} to {shipment.get('destination_port')}.
        Status: {shipment.get('status')}.
        Freight cost: ${shipment.get('freight_cost')}.
        Weight: {shipment.get('weight_kg')} kg.
        Delay reason: {shipment.get('delay_reason', 'None')}.
        """

    @staticmethod
    def create_inventory_document(item: dict) -> str:
        return f"""
        SKU {item.get('sku')}: {item.get('product_name')}.
        Category: {item.get('category')}.
        Warehouse: {item.get('warehouse_location')}.
        Stock: {item.get('stock_quantity')} units.
        Reorder level: {item.get('reorder_level')}.
        Unit cost: ${item.get('unit_cost')}.
        Supplier: {item.get('supplier_id')}.
        Lead time: {item.get('lead_time_days')} days.
        {"Critical stock level" if item.get('stock_quantity', 0) <= item.get('reorder_level', 0) else "Adequate stock"}.
        """

    @staticmethod
    def create_transaction_document(txn: dict) -> str:
        return f"""
        Transaction {txn.get('transaction_id')} - {txn.get('transaction_type')}.
        Category: {txn.get('category')}, Subcategory: {txn.get('subcategory', 'N/A')}.
        Amount: ${txn.get('amount')} {txn.get('currency', 'USD')}.
        Cost center: {txn.get('cost_center', 'N/A')}.
        Business unit: {txn.get('business_unit', 'N/A')}.
        Vendor: {txn.get('vendor_id', 'N/A')}.
        Notes: {txn.get('notes', 'None')}.
        """

    @staticmethod
    def create_report_document(report: dict) -> str:
        return f"""
        Report Type: {report.get('report_type')}.
        Period: {report.get('period_start')} to {report.get('period_end')}.
        Agents used: {report.get('agents_used')}.
        Insights: {report.get('insights_count')} insights generated.
        Recommendations: {report.get('recommendations_count')} actions recommended.
        Summary: {report.get('summary', '')[:500]}
        """

    @staticmethod
    def create_alert_document(alert: dict) -> str:
        return f"""
        Alert: {alert.get('title')} ({alert.get('severity')}).
        Type: {alert.get('alert_type')}.
        Description: {alert.get('description')}.
        Affected entities: {alert.get('affected_entities')}.
        Stakeholders notified: {alert.get('stakeholders')}.
        Status: {"Acknowledged" if alert.get('acknowledged_at') else "Pending"}.
        """