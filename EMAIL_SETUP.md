# 📧 EMAIL SETUP GUIDE - Supplier Order Notifications

## Overview
The system can automatically send email alerts to suppliers when purchase orders are created. This guide shows how to set it up.

---

## ⚙️ SETUP (Choose One Option)

### **OPTION 1: Gmail (Recommended)**

1. **Enable 2-Factor Authentication:**
   - Go to: https://myaccount.google.com/security
   - Scroll to "2-Step Verification"
   - Enable it if not already enabled

2. **Generate App Password:**
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and "Windows Computer"
   - Google will generate a 16-character password
   - Copy this password

3. **Create `.env` file in project folder:**
   ```
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   SENDER_EMAIL=your_email@gmail.com
   SENDER_PASSWORD=xxxxxxxxxxxxxxxx
   ```

4. **Replace with your values:**
   - `your_email@gmail.com` → Your Gmail address (e.g., orders@mycompany.com)
   - `xxxxxxxxxxxxxxxx` → The 16-character app password (without spaces)

---

### **OPTION 2: Office 365 / Outlook**

```
SMTP_SERVER=smtp.office365.com
SMTP_PORT=587
SENDER_EMAIL=your_email@company.com
SENDER_PASSWORD=your_password
```

---

### **OPTION 3: Other Email Providers**

| Provider | SMTP Server | Port |
|----------|-------------|------|
| Yahoo | smtp.mail.yahoo.com | 587 |
| Sendgrid | smtp.sendgrid.net | 587 |
| AWS SES | email-smtp.[region].amazonaws.com | 587 |

---

## 📋 Supplier Email Configuration in App

When adding suppliers in the app:

1. Go to **Suppliers** tab
2. Add supplier with:
   - **Supplier name**: e.g., "ABC Distributor"
   - **Contact person**: e.g., "John Doe"
   - **Email address**: e.g., "supplier@example.com"
   - **Phone number**: enter the supplier's contact number
   - **Lead time**: e.g., "5 days"
   - **Reliability score**: e.g., "4.5"

---

## 📤 How Email Notifications Work

### **Automatic Emails Send When:**
1. You record sales that trigger low stock alerts
2. You click "📦 Order" button in Auto Procurement

### **Email Contains:**
- Order ID
- Product name and quantity
- Estimated arrival date
- Professional HTML format

### **Example Email:**
```
Subject: 📦 New Purchase Order #123 - Tata Salt

Dear ABC Distributor,

A new purchase order has been placed with you:

Order ID: 123
Product: Tata Salt
Quantity: 100 units
Estimated Arrival: 2026-03-25

Please confirm receipt and confirm delivery timeline.

Best regards,
AI Inventory Management System
```

---

## 🧪 Testing Email

1. Ensure `.env` file is created with valid credentials
2. Go to **Auto Procurement** tab
3. Click "📦 Create Order" for a low-stock product
4. Check supplier's email inbox
5. Look for the order notification

---

## ⚠️ Troubleshooting

**Email not sending?**
- Check `.env` file exists and has correct values
- Verify Gmail/Outlook password is correct
- Enable "Less secure apps" if using Gmail (older method)
- Check your internet connection

**"Authentication failed" error?**
- Make sure you're using App Password (not regular Gmail password)
- Re-generate App Password from Account settings
- Clear any cached credentials

**Supplier didn't receive email?**
- Check email address is spelled correctly
- Check supplier's spam/junk folder
- Verify the email service isn't blocking your sender email

---

## 📱 SMS Notifications (Future)

SMS support uses Twilio. To enable:

1. Create Twilio account: https://www.twilio.com/
2. Get credentials (Account SID, Auth Token, Phone Number)
3. Add to `.env`:
   ```
   TWILIO_ACCOUNT_SID=your_account_sid
   TWILIO_AUTH_TOKEN=your_auth_token
   TWILIO_PHONE_NUMBER=+1234567890
   ```
4. Uncomment SMS code in `notifications.py`

---

## 🔐 Security Notes

- **Never commit `.env` file to GitHub**
- Use App Passwords for Gmail, not your actual password
- Rotate credentials periodically
- Use environment variables in production, not `.env` files

---

## 📞 Support

If issues persist:
1. Check notification logs in the app console
2. Verify supplier contact information
3. Test with a known working email address first
