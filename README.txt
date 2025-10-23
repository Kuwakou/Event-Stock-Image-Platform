# 📸 Event Stock Image Platform

**Event Stock Image Platform** is a web-based stock image service focused on **event and festival photography**.  
It connects users who need authentic event photos with photographers and organisers who provide them.  

Users can search, filter, and purchase event photos by category, date, or location, while vendors can manage their image portfolios and licensing options — all in a clean, responsive interface.

---

## 🏷️ Badges

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-3.1.0-lightgrey?logo=flask)
![Database](https://img.shields.io/badge/Database-MySQL-blue?logo=mysql)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Development-orange)

---

## ✨ Key Features

### 👥 For Users
- 🔍 Discover authentic event photos with advanced search and filters  
- 📷 View detailed image metadata (event name, location, date, photographer)  
- 🛒 Add images to cart and download after secure checkout  
- 📄 Access under different license types — Free, Editorial, or Commercial  

### 📸 For Vendors
- 📤 Upload and tag new event images  
- 💼 Set license types and pricing  
- 📊 Manage portfolio via an intuitive dashboard  

### ⚙️ For Admins
- 👤 Role-based access (Admin, Vendor, User)  
- 🧾 Manage users, vendors, and content  
- 🧩 Oversee uploads, transactions, and moderation  

---

## 💻 Tech Stack

| Layer | Technology |
|-------|-------------|
| **Frontend** | HTML5, CSS3, Bootstrap |
| **Backend** | Flask (Python), Jinja2 |
| **Database** | MySQL |
| **Environment** | Python Virtualenv |

---

## 🧩 Project Structure

event-stock-image-platform/
│
├── project/ # Main Flask application package
│ ├── templates/ # Jinja2 HTML templates
│ ├── static/ # CSS, JS, and image assets
│ ├── routes/ # Flask route definitions
│ ├── forms/ # WTForms for input validation
│ └── db.py # Database connection and logic
│
├── requirements.txt # Python dependencies
├── run.py # Entry point for running Flask
└── README.md # Project documentation

---

## ⚙️ Setup and Run Instructions

### 1️⃣ Create a virtual environment
```bash
python3 -m venv venv

source venv/bin/activate
venv\Scripts\activate

pip install -r requirements.txt
python3 run.py
The app will be available at 👉 http://127.0.0.1:5000

🔒 Access Roles
Role	Permissions
Admin	Manage users, vendors, uploads, and sales
Vendor	Upload and license event photos
User	Browse, search, and download licensed images

🚀 Future Enhancements

💳 Payment gateway integration (Stripe / PayPal)

⭐ Image review and rating system

🌍 Multi-language and currency support

🤖 AI-powered image tagging and recommendations