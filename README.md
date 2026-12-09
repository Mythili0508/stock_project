# AI & RAG-Based Smart Inventory Management and Auto Procurement System

This repository is a working prototype for a final year project based on the provided document:

- Real-time stock tracking
- AI demand forecasting
- RAG-based explanation for reorder decisions
- Auto purchase order generation

## ✅ Features implemented

- Product catalog and supplier management (SQLite)
- Sales entry with stock decrement and sale logging
- Low stock detection with threshold alerts
- Demand forecasting (linear regression + fallback average)
- Simple RAG module with Sentence Transformers + FAISS
- Auto purchase order suggestion + persistent ledger
- Streamlit UI with dashboard, forecasts, and procurement flow

## 🛠️ Install & run

1. Open terminal in `c:\Users\lokes\Downloads\stock_project`
2. Create and activate Python venv (recommended)

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

3. Start Streamlit app

```powershell
streamlit run app.py
```

4. Open browser at `http://localhost:8501`

## 📁 File structure

- `app.py` : main Streamlit frontend + business logic
- `db.py` : sqlite database helper and operations
- `model.py` : demand forecasting module
- `rag.py` : retrieval-augmented generation module on local store
- `requirements.txt` : Python dependencies
- `README.md` : project documentation

## 🔧 How to use

- `Products` tab: Add SKUs and set thresholds
- `Sales` tab: Record sales and watch stock decrease
- `Forecast` tab: Forecast demand per product
- `Auto Procurement` tab: Suggest reorder quantities and create POs
- `Suppliers` tab: Define suppliers with reliability
- `Settings` tab: Run RAG analysis for explainability

## 💡 Extension ideas

- Add authentication (role-based access)
- Include REST API with FastAPI
- Add analytics charts for trends
- Add IoT integration (remote stock updates)
- Export purchase orders as PDF
