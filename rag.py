from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from db import list_products, list_suppliers, list_purchase_orders, get_sales_history

EMBED_MODEL_NAME = "all-MiniLM-L6-v2"


class RAGEngine:
    def __init__(self):
        self.encoder = SentenceTransformer(EMBED_MODEL_NAME)
        self.index = None
        self.texts = []

    def build_index(self):
        docs = []
        for p in list_products():
            docs.append(f"Product {p['name']} SKU {p['sku']} stock {p['stock']} reorder threshold {p['reorder_threshold']}")
            sales = get_sales_history(p["id"])
            if sales:
                sold = sum([s["quantity"] for s in sales])
                docs.append(f"product {p['name']} sold total {sold} units")
        for s in list_suppliers():
            docs.append(f"Supplier {s['name']} reliability {s['reliability_score']} lead {s['lead_time_days']} days")
        for o in list_purchase_orders():
            docs.append(f"PO for product id {o['product_id']} qty {o['quantity']} status {o['status']}")

        self.texts = docs
        if not docs:
            self.index = None
            return

        embeddings = self.encoder.encode(docs, convert_to_numpy=True)
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)

    def query(self, q, top_k=3):
        if not self.index or len(self.texts) == 0:
            return []
        q_emb = self.encoder.encode([q], convert_to_numpy=True)
        dists, idx = self.index.search(q_emb, top_k)
        result = []
        for i in idx[0]:
            if i < len(self.texts):
                result.append(self.texts[i])
        return result

    def analyze_for_product(self, product):
        if not product:
            return "No product found for RAG analysis."
        query = f"product {product['name']} current stock {product['stock']} reorder_th {product['reorder_threshold']}"
        hits = self.query(query, top_k=4)
        if not hits:
            return "No similar historical data available yet."
        return "\n".join(hits)
