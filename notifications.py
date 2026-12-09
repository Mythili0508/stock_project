import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from datetime import datetime
from dotenv import load_dotenv
from manager_config import MANAGER_EMAIL, MANAGER_PHONE

# Load environment variables from .env file
load_dotenv()

# Configuration - User should set these environment variables
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "")


def send_order_alert_email(supplier_name, supplier_email, product_name, quantity, order_id, estimated_arrival):
    """Send order placement notification to supplier"""
    try:
        if not supplier_email or supplier_email.lower() == "none":
            print(f"⚠️  No email for {supplier_name}, skipping email")
            return False
        
        subject = f"📦 New Purchase Order #{order_id} - {product_name}"
        
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>New Purchase Order Received</h2>
                <p>Dear <strong>{supplier_name}</strong>,</p>
                
                <p>A new purchase order has been placed with you:</p>
                
                <table style="border-collapse: collapse; width: 100%; margin: 20px 0;">
                    <tr style="background-color: #f0f0f0;">
                        <td style="border: 1px solid #ddd; padding: 10px;"><strong>Order ID</strong></td>
                        <td style="border: 1px solid #ddd; padding: 10px;">{order_id}</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #ddd; padding: 10px;"><strong>Product</strong></td>
                        <td style="border: 1px solid #ddd; padding: 10px;">{product_name}</td>
                    </tr>
                    <tr style="background-color: #f0f0f0;">
                        <td style="border: 1px solid #ddd; padding: 10px;"><strong>Quantity</strong></td>
                        <td style="border: 1px solid #ddd; padding: 10px;">{quantity} units</td>
                    </tr>
                    <tr>
                        <td style="border: 1px solid #ddd; padding: 10px;"><strong>Estimated Arrival</strong></td>
                        <td style="border: 1px solid #ddd; padding: 10px;">{estimated_arrival}</td>
                    </tr>
                </table>
                
                <p>Please confirm receipt and confirm delivery timeline.</p>
                
                <p>Best regards,<br/>
                <strong>AI Inventory Management System</strong></p>
                
                <hr style="margin-top: 30px; border: none; border-top: 1px solid #ddd;">
                <p style="font-size: 12px; color: #666;">
                    This is an automated message. Please do not reply to this email.
                </p>
            </body>
        </html>
        """
        
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = SENDER_EMAIL
        message["To"] = supplier_email
        
        # Attach HTML
        message.attach(MIMEText(html_body, "html"))
        
        # Send email
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            try:
                server.login(SENDER_EMAIL, SENDER_PASSWORD)
                server.sendmail(SENDER_EMAIL, supplier_email, message.as_string())
                print(f"✅ Email sent to {supplier_email}")
                return True
            except smtplib.SMTPAuthenticationError:
                print(f"⚠️  Email not sent - Authentication failed. Set valid SENDER_EMAIL and SENDER_PASSWORD")
                return False
    except Exception as e:
        print(f"❌ Email error: {str(e)}")
        return False


def send_sms_alert(phone_number, message_text):
    """Send SMS alert to supplier (using a service like Twilio)"""
    try:
        if not phone_number or len(phone_number) < 10:
            print(f"⚠️  Invalid phone number: {phone_number}")
            return False
        
        # Placeholder for SMS service (Twilio, AWS SNS, etc.)
        # For now, just log it
        print(f"📱 SMS Alert (simulated): {phone_number}")
        print(f"   Message: {message_text}")
        
        # To use real SMS service like Twilio, uncomment below:
        # from twilio.rest import Client
        # account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        # auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        # client = Client(account_sid, auth_token)
        # message = client.messages.create(
        #     body=message_text,
        #     from_=os.getenv("TWILIO_PHONE_NUMBER"),
        #     to=phone_number
        # )
        # return True
        
        return True
    except Exception as e:
        print(f"❌ SMS error: {str(e)}")
        return False


def send_order_notifications(supplier_name, supplier_email, supplier_phone, product_name, quantity, order_id, estimated_arrival):
    """Send both email and SMS notifications for order placement"""
    results = {
        "email": False,
        "sms": False
    }
    
    print(f"\n📢 Sending order notifications for Order #{order_id}...")
    
    # Send email
    if supplier_email:
        results["email"] = send_order_alert_email(
            supplier_name, 
            supplier_email, 
            product_name, 
            quantity, 
            order_id, 
            estimated_arrival
        )
    
    # Send SMS
    if supplier_phone:
        sms_message = f"New Order: {quantity} units of {product_name} (Order ID: {order_id}). ETA: {estimated_arrival}"
        results["sms"] = send_sms_alert(supplier_phone, sms_message)
    
    return results


def send_manager_notification(manager_email, manager_phone, order_details):
    """Send comprehensive order summary to manager"""
    try:
        subject = f"📦 Purchase Orders Summary - {len(order_details)} Items"
        
        # Build order details table
        order_rows = ""
        total_quantity = 0
        for order in order_details:
            total_quantity += order['quantity']
            order_rows += f"""
            <tr style="border-bottom: 1px solid #ddd;">
                <td style="padding: 8px;">{order['product_name']}</td>
                <td style="padding: 8px;">{order['quantity']} units</td>
                <td style="padding: 8px;">{order['supplier_name']}</td>
                <td style="padding: 8px;">{order['reason']}</td>
                <td style="padding: 8px;">{order['eta']}</td>
            </tr>
            """
        
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; background-color: #f5f5f5;">
                <div style="max-width: 900px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <div style="text-align: center; border-bottom: 3px solid #2e7d32; padding-bottom: 15px; margin-bottom: 20px;">
                        <h1 style="color: #2e7d32; margin: 0;">📦 Auto Procurement Alert</h1>
                        <p style="color: #666; margin: 5px 0;">Purchase Orders Summary</p>
                    </div>
                    
                    <div style="background: #e8f5e9; border-left: 4px solid #2e7d32; padding: 15px; margin-bottom: 20px;">
                        <h3 style="margin: 0; color: #2e7d32;">✅ Order Status</h3>
                        <p style="margin: 5px 0; color: #555;"><strong>{len(order_details)}</strong> purchase orders created</p>
                        <p style="margin: 5px 0; color: #555;">Total quantity: <strong>{total_quantity}</strong> units</p>
                    </div>
                    
                    <h3 style="color: #333; margin-top: 20px;">Order Details:</h3>
                    <table style="width: 100%; border-collapse: collapse; background: #fafafa;">
                        <thead>
                            <tr style="background: #2e7d32; color: white;">
                                <th style="padding: 12px; text-align: left;">Product</th>
                                <th style="padding: 12px; text-align: left;">Quantity</th>
                                <th style="padding: 12px; text-align: left;">Supplier</th>
                                <th style="padding: 12px; text-align: left;">Reason</th>
                                <th style="padding: 12px; text-align: left;">Estimated Arrival</th>
                            </tr>
                        </thead>
                        <tbody>
                            {order_rows}
                        </tbody>
                    </table>
                    
                    <div style="margin-top: 20px; background: #fff3cd; border-left: 4px solid #ff9800; padding: 15px;">
                        <h4 style="color: #ff6f00; margin-top: 0;">⚠️ Action Required:</h4>
                        <ul style="color: #555; margin: 10px 0;">
                            <li>Monitor supplier confirmations</li>
                            <li>Track estimated arrival dates</li>
                            <li>Verify stock upon receipt</li>
                            <li>Update order status in system</li>
                        </ul>
                    </div>
                    
                    <div style="margin-top: 20px; padding-top: 15px; border-top: 1px solid #ddd; color: #666; font-size: 12px;">
                        <p style="margin: 0;">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                        <p style="margin: 5px 0;">This is an automated alert from AI Inventory Management System</p>
                    </div>
                </div>
            </body>
        </html>
        """
        
        # Send email to manager
        if manager_email and manager_email.lower() != "none":
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = SENDER_EMAIL
            message["To"] = manager_email
            message.attach(MIMEText(html_body, "html"))
            
            try:
                with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                    server.starttls()
                    server.login(SENDER_EMAIL, SENDER_PASSWORD)
                    server.sendmail(SENDER_EMAIL, manager_email, message.as_string())
                    print(f"✅ Manager email sent to {manager_email}")
                    return True
            except smtplib.SMTPAuthenticationError:
                print(f"⚠️ Manager email not sent - Authentication failed")
                return False
        else:
            print(f"⚠️ No manager email provided")
            return False
    except Exception as e:
        print(f"❌ Manager notification error: {str(e)}")
        return False
