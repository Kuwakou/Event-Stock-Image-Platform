📸 Event Stock Image Platform
This project is a stock image service centred on event and festival photography.
It connects users who need authentic event photos with photographers or organisers who provide them.
Users can search and filter images by event type, date, and location, and sort results by latest or popularity. Each photo contains metadata such as event name, shooting date, location, and photographer. Based on the chosen license, images can be added to the cart and downloaded after payment.
Vendors can upload and tag new images, set license types (e.g., free, editorial, commercial), and manage their portfolio. These features provide a reliable way for vendors to distribute and profit from their work, while users can efficiently access the images they need.

✨ Features
🔍 Discover event photos with search & filters
📷 public gallery for customer
   * view image thumbnail, title, uploaded_date, price, resolution, license, event, categories, vendor_name
   * go to item detail page
🛒 Add to cart and download after secure checkout
📊 Vendor gallery for specific vendor
   * vendor can view their own gallery
   * every vendor can view other vendor's gallery
🎆 Vendor management (Dashboard)
   * every vendor can manage their own images (upload, read, edit, delete)
   * not permitted for accessing another vendor's gallery
🟣 Admin management (Dashboard)
   * Admin tabs for managing all images, users, orders, categories, events, licenses (create, read, edit, delete)
👤 Role-based access for admins, vendors, and users
🎨 Responsive UI
  * support small size for mobile with hamburger menus on navigation
  * desktop, tablet size will include wide version of navigation, header, footer

💻 Tech Stack
- Frontend: HTML5, CSS3, Bootstrap
- Backend: Flask, Jinja2
- Database: MySQL

📋 Setup & Run Instructions
1. Create a virtual environment:
   python3 -m venv venv

2. Activate the virtual environment:
   source venv/bin/activate        # macOS/Linux
   venv\Scripts\activate          # Windows

3. Install dependencies:
   pip install -r requirements.txt

4. Run the application:
   python3 run.py

> The application will be available at http://127.0.0.1:5000
