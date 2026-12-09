import streamlit as st
from dotenv import load_dotenv
from db import init_db, add_product, list_products, add_supplier, list_suppliers, record_sale, get_low_stock_products, get_product, get_sales_history, create_purchase_order, list_purchase_orders, update_stock, update_purchase_order_status
from manager_config import MANAGER_EMAIL, MANAGER_PHONE
from notifications import send_order_notifications, send_manager_notification
from datetime import datetime

# Load environment variables from .env file
load_dotenv()

st.set_page_config(page_title="Smart Inventory + Auto Procurement", layout="wide")

init_db()

st.title("AI & RAG-Based Smart Inventory Management and Auto Procurement")

menu = st.sidebar.selectbox("Navigation", ["Dashboard", "Products", "Sales", "Suppliers", "Forecast", "Auto Procurement", "Settings"])

if menu == "Dashboard":
    st.header("📊 Dashboard")
    products = list_products()
    low_stock = get_low_stock_products()
    st.metric("Total SKUs", len(products))
    st.metric("Low stock products", len(low_stock))

    if products:
        st.subheader("Low stock products")
        st.table(low_stock)
    else:
        st.info("No products found. Add your first product in Products tab.")

if menu == "Products":
    st.header("📦 Product Management")
    with st.form("add_product_form"):
        sku = st.text_input("SKU")
        name = st.text_input("Name")
        category = st.text_input("Category")
        unit_price = st.number_input("Unit price", min_value=0.0, value=1.0)
        stock = st.number_input("Initial stock", min_value=0, value=0)
        reorder_threshold = st.number_input("Reorder threshold", min_value=0, value=10)
        submitted = st.form_submit_button("Add Product")
    if submitted:
        if not sku or not name:
            st.error("SKU and Name are required")
        else:
            add_product(sku, name, category, unit_price, stock, reorder_threshold)
            st.success(f"Product {name} added")
    st.subheader("Product list")
    st.table(list_products())

if menu == "Suppliers":
    st.header("🔗 Supplier Management")
    with st.form("supplier_form"):
        name = st.text_input("Supplier name")
        contact = st.text_input("Contact person")
        email = st.text_input("Email address")
        phone = st.text_input("Phone number")
        lead_time = st.number_input("Lead time (days)", min_value=0, value=7)
        reliability = st.slider("Reliability score", min_value=0.0, max_value=5.0, value=4.0, step=0.1)
        submitted = st.form_submit_button("Add Supplier")
    if submitted:
        if not name or not email or not phone:
            st.error("Supplier name, email, and phone are required")
        else:
            add_supplier(name, contact, email, phone, lead_time, reliability)
            st.success(f"Supplier {name} added with email {email} and phone {phone}")
    
    st.subheader("Supplier list")
    suppliers = list_suppliers()
    if suppliers:
        for s in suppliers:
            with st.expander(f"📋 {s['name']}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Contact:** {s.get('contact', 'N/A')}")
                    st.write(f"**Email:** {s.get('email', 'N/A')}")
                with col2:
                    st.write(f"**Phone:** {s.get('phone', 'N/A')}")
                    st.write(f"**Lead time:** {s['lead_time_days']} days")
                st.write(f"**Reliability Score:** {s['reliability_score']} ⭐")
    else:
        st.info("No suppliers added yet")

if menu == "Sales":
    st.header("🛒 Sales Entry")
    products = list_products()
    
    # Initialize session state for cart
    if 'cart' not in st.session_state:
        st.session_state.cart = []
    
    if not products:
        st.info("No products found. Add products first.")
    else:
        # Section 1: Add to Cart
        st.subheader("➕ Add Products to Cart")
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            product_id = st.selectbox("Select product", [p["id"] for p in products], format_func=lambda x: next(p["name"] for p in products if p["id"] == x), key="sales_product_select")
        
        with col2:
            quantity = st.number_input("Qty", min_value=1, value=1, key="sales_qty_input")
        
        with col3:
            if st.button("➕ Add to Cart", key="add_to_cart_btn"):
                product = get_product(product_id)
                if product:
                    # Check if product already in cart
                    existing = next((item for item in st.session_state.cart if item["product_id"] == product_id), None)
                    if existing:
                        existing["quantity"] += quantity
                        st.success(f"Updated {product['name']} quantity to {existing['quantity']}")
                    else:
                        st.session_state.cart.append({
                            "product_id": product_id,
                            "name": product["name"],
                            "price": product["unit_price"],
                            "quantity": quantity,
                            "total": product["unit_price"] * quantity
                        })
                        st.success(f"Added {product['name']} x{quantity}")
        
        # Section 2: Display Cart
        if st.session_state.cart:
            st.subheader("🛒 Shopping Cart")
            
            # Create cart with editable quantities
            cart_df = []
            total_amount = 0
            
            # Display cart items with quantity controls
            for idx, item in enumerate(st.session_state.cart):
                item_total = item["total"]
                total_amount += item_total
                
                col1, col2, col3, col4, col5, col6 = st.columns([3, 1, 1, 1, 1, 1])
                
                with col1:
                    st.write(f"**{item['name']}**")
                
                with col2:
                    st.write(f"₹{item['price']:.0f}")
                
                with col3:
                    if st.button("-", key=f"dec_{idx}", help="Decrease quantity"):
                        if item["quantity"] > 1:
                            item["quantity"] -= 1
                            item["total"] = item["price"] * item["quantity"]
                            st.rerun()
                        else:
                            st.session_state.cart.pop(idx)
                            st.rerun()
                
                with col4:
                    st.write(f"**{item['quantity']}  **")
                
                with col5:
                    if st.button("+", key=f"inc_{idx}", help="Increase quantity"):
                        item["quantity"] += 1
                        item["total"] = item["price"] * item["quantity"]
                        st.rerun()
                
                with col6:
                    if st.button("🗑️", key=f"del_{idx}", help="Remove entire product"):
                        st.session_state.cart.pop(idx)
                        st.rerun()
            
            st.divider()
            
            # Cart Summary
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Items in Cart", len(st.session_state.cart))
            with col2:
                st.metric("Total Quantity", sum(item["quantity"] for item in st.session_state.cart))
            with col3:
                total_amount = sum(item["total"] for item in st.session_state.cart)
                st.metric("Total Amount", f"₹{total_amount:.0f}")
            
            # Clear cart button
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🗑️ Clear Entire Cart"):
                    st.session_state.cart = []
                    st.rerun()
            
            with col2:
                pass
            
            st.divider()
            
            # Record all sales
            if st.button("✅ Record All Sales", key="record_all_sales", type="primary"):
                success_count = 0
                low_stock_alerts = []
                
                for item in st.session_state.cart:
                    if record_sale(item["product_id"], item["quantity"]):
                        success_count += 1
                        
                        # Check if this product is now low stock
                        product = get_product(item["product_id"])
                        if product and product["stock"] <= product["reorder_threshold"]:
                            low_stock_alerts.append({
                                "name": product["name"],
                                "current_stock": product["stock"],
                                "threshold": product["reorder_threshold"]
                            })
                
                if success_count == len(st.session_state.cart):
                    st.success(f"✅ All {success_count} items recorded successfully!")
                    
                    # Show low stock alerts if any
                    manager_orders = []  # Collect orders for manager notification
                    if low_stock_alerts:
                        st.warning("⚠️ **Low Stock Alert!** The following products need reordering:")
                        for alert in low_stock_alerts:
                            st.write(f"• **{alert['name']}**: Stock {alert['current_stock']} ≤ Threshold {alert['threshold']}")
                        
                        # Auto-generate procurement suggestions
                        st.info("🔄 **Auto Procurement Suggestions:**")
                        
                        for alert in low_stock_alerts:
                            product = next((p for p in products if p["name"] == alert["name"]), None)
                            if product:
                                # Get sales history for forecasting
                                history = get_sales_history(product["id"])
                                from model import DemandForecaster

                                forecaster = DemandForecaster()
                                forecaster.train(history)
                                pred = forecaster.predict_next_days(7, history)
                                expected_next_week = sum(pred)
                    
                                # Suggest reorder quantity (forecast + buffer)
                                suggestion = max(int(expected_next_week * 1.2) - product["stock"], 1)
                    
                                # Get best supplier
                                suppliers = list_suppliers()
                                if suppliers:
                                    best_supplier = suppliers[0]  # Best reliability score
                                    reason = f"Auto reorder: Stock {product['stock']} ≤ {product['reorder_threshold']}, forecast {int(expected_next_week)} units/week"
                                    # Automatically create purchase order and send notifications
                                    if create_purchase_order(product["id"], best_supplier["id"], suggestion, reason):
                                        send_order_notifications(
                                            best_supplier['name'],
                                            best_supplier.get('email', ''),
                                            best_supplier.get('phone', ''),
                                            product['name'],
                                            suggestion,
                                            product['id'],
                                            product.get('last_updated', 'N/A')[:10]
                                        )
                                        manager_orders.append({
                                            'product_name': product['name'],
                                            'quantity': suggestion,
                                            'supplier_name': best_supplier['name'],
                                            'reason': reason,
                                            'eta': (datetime.now() + __import__('datetime').timedelta(days=best_supplier['lead_time_days'])).strftime('%Y-%m-%d')
                                        })
                                        st.success(f"✅ Order created for {product['name']} and notification sent to {best_supplier['name']}")
                                    else:
                                        st.error(f"❌ Failed to create order for {product['name']}")
                        
                        # Send summary to manager if any orders were created
                        if manager_orders:
                            st.divider()
                            st.markdown("### 📧 Manager Notification")
                            if send_manager_notification(
                                MANAGER_EMAIL,
                                MANAGER_PHONE,
                                manager_orders
                            ):
                                st.info(f"📧 Manager notified via email about {len(manager_orders)} purchase order(s)")
                            else:
                                st.warning("Manager notification was not sent. Check MANAGER_EMAIL and SMTP settings in .env.")
                    
                    st.session_state.cart = []
                    st.rerun()
                else:
                    st.warning(f"⚠️ Only {success_count}/{len(st.session_state.cart)} items recorded")
        else:
            st.info("Cart is empty. Add products to get started.")
    
    # Section 3: Sales History
    st.divider()
    st.subheader("📊 Recent Sales History")
    all_sales_text = []
    for p in products:
        sh = get_sales_history(p["id"])
        if sh:
            for r in sh[-3:]:
                all_sales_text.append({"product": p["name"], "qty": r["quantity"], "amount": f"₹{r['sale_amount']:.0f}", "when": r["sold_at"]})
    
    if all_sales_text:
        st.dataframe(all_sales_text, use_container_width=True)
    else:
        st.info("No sales recorded yet")

if menu == "Forecast":
    st.header("🤖 Demand Forecast")
    products = list_products()
    if not products:
        st.info("No products loaded")
    else:
        product_id = st.selectbox("Product for forecast", [p["id"] for p in products], format_func=lambda x: next(p["name"] for p in products if p["id"] == x))
        days = st.slider("Forecast horizon (days)", min_value=3, max_value=30, value=7)
        if st.button("Run forecast"):
            history = get_sales_history(product_id)
            from model import DemandForecaster

            forecaster = DemandForecaster()
            trained = forecaster.train(history)
            summary = forecaster.forecast_summary(history, days)
            st.metric("Model trained", "Yes" if trained else "Fallback" )
            st.json(summary)
            st.line_chart(summary["daily"])

if menu == "Auto Procurement":
    st.header("⚙ Auto Procurement")
    
    # Show current low stock products
    low_stock = get_low_stock_products()
    st.subheader("⚠️ Low Stock Products")
    
    if low_stock:
        for p in low_stock:
            st.markdown(f"### {p['name']} (Stock {p['stock']} < {p['reorder_threshold']})")
            
            # Get sales history for forecasting
            history = get_sales_history(p["id"])
            from model import DemandForecaster

            forecaster = DemandForecaster()
            forecaster.train(history)
            pred = forecaster.predict_next_days(7, history)
            expected_next_week = sum(pred)
            
            # Suggest reorder quantity
            suggestion = max(int(expected_next_week * 1.2) - p["stock"], 1)
            
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                st.write(f"**Forecast (7 days):** {int(expected_next_week)} units")
                st.write(f"**Suggested reorder:** {suggestion} units")
            with col2:
                suppliers = list_suppliers()
                if suppliers:
                    best_supplier = suppliers[0]  # Best reliability score
                    st.write(f"**Best Supplier:** {best_supplier['name']}")
                    st.write(f"Lead time: {best_supplier['lead_time_days']} days")
                else:
                    st.warning("No suppliers available")
            with col3:
                if suppliers:
                    reason = f"Low stock alert: Current {p['stock']} ≤ {p['reorder_threshold']}, forecast {int(expected_next_week)} units/week"
                    if st.button(f"📦 Create Order", key=f"manual_order_{p['id']}", help=f"Order {suggestion} units from {best_supplier['name']}"):
                        if create_purchase_order(p["id"], best_supplier["id"], suggestion, reason):
                            # Send notification to supplier
                            send_order_notifications(
                                best_supplier['name'],
                                best_supplier.get('email', ''),
                                best_supplier.get('phone', ''),
                                p['name'],
                                suggestion,
                                p['id'],
                                p.get('last_updated', 'N/A')[:10]
                            )
                            
                            # Send manager notification
                            manager_order = [{
                                'product_name': p['name'],
                                'quantity': suggestion,
                                'supplier_name': best_supplier['name'],
                                'reason': reason,
                                'eta': (datetime.now() + __import__('datetime').timedelta(days=best_supplier['lead_time_days'])).strftime('%Y-%m-%d')
                            }]
                            if send_manager_notification(MANAGER_EMAIL, MANAGER_PHONE, manager_order):
                                st.success(f"✅ Order created for {p['name']} and notifications sent")
                            else:
                                st.warning(f"Order created for {p['name']}, but the manager notification was not sent. Check .env settings.")
                            st.rerun()
                        else:
                            st.error(f"❌ Failed to create order for {p['name']}")
    else:
        st.success("✅ All products are above reorder threshold!")
    
    st.divider()
    
    # Show purchase orders
    st.subheader("📋 Purchase Orders")
    orders = list_purchase_orders()
    
    if orders:
        # Group orders by status
        pending_orders = [o for o in orders if o['status'] == 'PENDING']
        completed_orders = [o for o in orders if o['status'] != 'PENDING']
        
        if pending_orders:
            st.markdown("### 🟡 Pending Orders")
            for order in pending_orders:
                product = get_product(order['product_id'])
                supplier = next((s for s in list_suppliers() if s['id'] == order['supplier_id']), None)
                
                col1, col2, col3, col4, col5 = st.columns([2, 1, 1, 1, 1])
                with col1:
                    st.write(f"**{product['name'] if product else 'Unknown'}**")
                with col2:
                    st.write(f"Qty: {order['quantity']}")
                with col3:
                    st.write(f"Supplier: {supplier['name'] if supplier else 'Unknown'}")
                with col4:
                    st.write(f"ETA: {order['estimated_arrival'][:10]}")
                with col5:
                    if st.button("✅ Mark Complete", key=f"complete_{order['id']}", help="Mark order as received"):
                        if update_purchase_order_status(order['id'], 'COMPLETED'):
                            # Update product stock when order is received
                            product = get_product(order['product_id'])
                            if product:
                                update_stock(order['product_id'], order['quantity'])
                            st.success(f"✅ Order for {product['name'] if product else 'Unknown'} marked complete and stock updated")
                            st.rerun()
                        else:
                            st.error("❌ Failed to update order status")
        
        if completed_orders:
            st.markdown("### ✅ Completed Orders")
            for order in completed_orders:
                product = get_product(order['product_id'])
                supplier = next((s for s in list_suppliers() if s['id'] == order['supplier_id']), None)
                
                col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
                with col1:
                    st.write(f"**{product['name'] if product else 'Unknown'}**")
                with col2:
                    st.write(f"Qty: {order['quantity']}")
                with col3:
                    st.write(f"Supplier: {supplier['name'] if supplier else 'Unknown'}")
                with col4:
                    st.write(f"Completed: {order['created_at'][:10]}")
    else:
        st.info("No purchase orders yet")

if menu == "Settings":
    st.header("⚙ Settings & RAG insights")
    products = list_products()
    if products:
        pid = st.selectbox("Select product for RAG reasoning", [p['id'] for p in products], format_func=lambda x: next(p['name'] for p in products if p['id'] == x))
        p = get_product(pid)
        if st.button("Run RAG analysis"):
            from rag import RAGEngine

            rag = RAGEngine()
            rag.build_index()
            insights = rag.analyze_for_product(p)
            st.text_area("RAG reasoning", insights, height=220)
    st.markdown("---")
    st.markdown("### How it works")
    st.write("Real-time stock + AI demand forecast + retrieval aided reasoning for order decisions.")
