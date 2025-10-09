
CREATE DATABASE IF NOT EXISTS IFN582;
USE IFN582;

DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS cart_items;
DROP TABLE IF EXISTS cart; File "C:\Users\Yi Ting\AppData\Local\Programs\Python\Python313\Lib\site-packages\MySQLdb\cursors.py", line 330, in _query  
    db.query(q)
    ~~~~~~~~^^^
  File "C:\Users\Yi Ting\AppData\Local\Programs\Python\Python313\Lib\site-packages\MySQLdb\connections.py", line 280, in query
    _mysql.connection.query(self, query)
    ~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^
MySQLdb.ProgrammingError: (1064, "You have an error in your SQL syntax; check the manual that corresponds to your MySQL server version for the right syntax to use near 'Personal use only' at line 3")
DROP TABLE IF EXISTS image_license;
DROP TABLE IF EXISTS image_category;
DROP TABLE IF EXISTS licenses;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS images;
DROP TABLE IF EXISTS events;
DROP TABLE IF EXISTS users;

-- USERS
CREATE TABLE users (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(100) UNIQUE NOT NULL,
  password_hash VARCHAR(255),
  role ENUM('admin', 'vendor', 'customer') NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- EVENTS 
CREATE TABLE events (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  event_date DATE,
  location VARCHAR(255),
  description TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- IMAGES (event_id is NOT NULL, and FK uses ON DELETE RESTRICT)
CREATE TABLE image (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(255) NOT NULL,
  description TEXT,
  resolution VARCHAR(50),
  format VARCHAR(10),
  uploaded_at DATE,
  price DECIMAL(10,2),
  event_id INT NOT NULL,
  uploader_id INT,
  FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE RESTRICT,
  FOREIGN KEY (uploader_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX idx_image_event_id ON image(event_id);
CREATE INDEX idx_image_uploader_id ON image(uploader_id);

-- CATEGORIES
CREATE TABLE categories (
  id INT PRIMARY KEY,
  name VARCHAR(100) UNIQUE NOT NULL
);

-- IMAGE CATEGORY
CREATE TABLE image_category (
  image_id INT,
  category_id INT,
  added_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (image_id, category_id),
  FOREIGN KEY (image_id) REFERENCES image(id) ON DELETE CASCADE,
  FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
);
CREATE INDEX idx_image_category_image_id ON image_category(image_id);
CREATE INDEX idx_image_category_category_id ON image_category(category_id);

-- LICENSES 
CREATE TABLE licenses (
  id INT PRIMARY KEY,
  type VARCHAR(50) NOT NULL,
  terms TEXT
);

-- IMAGE LICENSE
CREATE TABLE image_license (
  image_id INT,
  license_id INT,
  price_override DECIMAL(10,2),
  PRIMARY KEY (image_id, license_id),
  FOREIGN KEY (image_id) REFERENCES image(id) ON DELETE CASCADE,
  FOREIGN KEY (license_id) REFERENCES licenses(id) ON DELETE CASCADE
);
CREATE INDEX idx_image_license_image_id ON image_license(image_id);
CREATE INDEX idx_image_license_license_id ON image_license(license_id);

-- CARTS 
CREATE TABLE cart (  <!--in mysql, name of this table is called "cart"-->
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  user_id INT UNIQUE NOT NULL,
  created_at DATETIME,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE INDEX idx_cart_user_id ON cart(user_id);

-- CART ITEMS
CREATE TABLE cartitem (
  cart_id INT NOT NULL,
  image_id INT NOT NULL,
  added_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (cart_id, image_id),
  FOREIGN KEY (cart_id) REFERENCES cart(id) ON DELETE CASCADE,
  FOREIGN KEY (image_id) REFERENCES image(id) ON DELETE CASCADE
);
CREATE INDEX idx_cartitem_cart_id ON cartitem(cart_id);
CREATE INDEX idx_cartitem_image_id ON cartitem(image_id);

-- ORDERS
CREATE TABLE orders (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  created_at DATETIME,
  status VARCHAR(50),
  total_amount DECIMAL(10,2),
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ORDER ITEMS
CREATE TABLE order_items (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  order_id INT NOT NULL,
  image_id INT NOT NULL,
  license_id INT NOT NULL,
  price DECIMAL(10,2) NOT NULL,
  quantity INT NOT NULL DEFAULT 1,
  CONSTRAINT fk_order_items_order
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
  CONSTRAINT fk_order_items_image
    FOREIGN KEY (image_id) REFERENCES image(id) ON DELETE RESTRICT,
  CONSTRAINT fk_order_items_license
    FOREIGN KEY (license_id) REFERENCES licenses(id) ON DELETE RESTRICT,
  UNIQUE KEY uq_order_item_unique (order_id, image_id, license_id),
  INDEX idx_order_items_order_id (order_id),
  INDEX idx_order_items_image_id (image_id),
  INDEX idx_order_items_license_id (license_id)
);

-- PAYMENTS
CREATE TABLE payments (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  order_id INT,
  amount DECIMAL(10,2),
  method VARCHAR(50),
  status VARCHAR(50),
  paid_at DATE,
  FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
);
CREATE INDEX idx_payments_order_id ON payments(order_id);

-- SAMPLE DATA INSERTS

-- USERS 
INSERT INTO users (id, name, email, role) VALUES
(1, 'Ada Admin', 'ada.admin@example.com', 'admin'),
(2, 'Nolan Admin', 'nolan.admin@example.com', 'admin'),
(3, 'Vera Vendor', 'vera.vendor@example.com', 'vendor'),
(4, 'Omar Vendor', 'omar.vendor@example.com', 'vendor'),
(5, 'Chloe Customer', 'chloe.customer@example.com', 'customer'),
(6, 'Ben Customer', 'ben.customer@example.com', 'customer');

-- EVENTS
INSERT INTO events (id, name, event_date, location, description) VALUES
(1, 'Brisbane Festival', '2025-09-07', 'South Bank, Brisbane', 'City-wide cultural festival featuring music and fireworks.'),
(2, 'QUT Open Day', '2025-08-10', 'QUT Gardens Point', 'University open day with campus tours.'),
(3, 'Riverfire', '2025-09-28', 'Brisbane River', 'Fireworks and drone show over the river.');

-- CATEGORIES
INSERT INTO categories (id, name) VALUES
(1, 'nature'), (2, 'architecture'), (3, 'event'), (4, 'night'), (5, 'day'), (6, 'festival');

-- LICENSES
INSERT INTO licenses (id, type, terms) VALUES
(1, 'non-commercial', 'Personal use only- no redistribution.'),
(2, 'commercial', 'Commercial use allowed with attribution.'),
(3, 'editorial', 'Editorial use in news and blogs only.');

-- IMAGES
INSERT INTO image (id, title, description, resolution, format, uploaded_at, price, event_id, uploader_id) VALUES
(1, 'River Sunset', 'Sunset over Brisbane River', '4000x2667', 'jpg', '2025-09-01', 9.99, 1, 3),
(2, 'City Skyline', 'Brisbane skyline at blue hour', '4096x2731', 'jpg', '2025-09-01', 12.0, 1, 3),
(3, 'Festival Crowd', 'Crowd enjoying live music', '3840x2160', 'jpg', '2025-09-07', 11.5, 1, 4),
(4, 'Lantern Installation', 'Art installation glowing at night', '4032x2268', 'jpg', '2025-09-07', 10.0, 1, 4),
(5, 'South Bank Arbour', 'Bougainvillea-covered arbour', '4000x2667', 'jpg', '2025-08-12', 8.5, 2, 3),
(6, 'Campus Lawn', 'Students on the lawn at QUT', '4000x2667', 'jpg', '2025-08-10', 7.5, 2, 3),
(7, 'Library Atrium', 'Modern interior architecture', '4096x2731', 'jpg', '2025-08-10', 9.0, 2, 4),
(8, 'Graduation Toss', 'Grads tossing caps', '4000x2667', 'jpg', '2025-07-15', 12.0, 2, 4),
(9, 'Drone Formation', 'Drone show over the river', '3840x2160', 'jpg', '2025-09-28', 13.5, 3, 3),
(10, 'Fireworks Burst', 'Long exposure fireworks', '6000x4000', 'jpg', '2025-09-28', 14.0, 3, 3),
(11, 'Riverside Path', 'Joggers in the morning light', '4000x2667', 'jpg', '2025-07-30', 6.99, 1, 4),
(12, 'Story Bridge', 'Iconic bridge at dusk', '4096x2731', 'jpg', '2025-07-30', 9.99, 1, 4),
(13, 'Market Stalls', 'Night market stalls', '4000x2667', 'jpg', '2025-09-06', 8.0, 1, 3),
(14, 'Botanic Gardens', 'Palm avenue', '4000x2667', 'jpg', '2025-08-05', 7.25, 2, 3),
(15, 'Museum Facade', 'Queensland Museum exterior', '4096x2731', 'jpg', '2025-08-05', 8.75, 2, 4);

-- IMAGE CATEGORIES
INSERT INTO image_category (image_id, category_id) VALUES
(1,1),(1,5),(2,2),(2,4),(3,3),(4,3),(4,4),(5,2),(6,1),(7,2),
(8,3),(9,3),(9,4),(10,3),(10,4),(11,1),(12,2),(13,3),(14,1),(15,2);

-- IMAGE LICENSES
INSERT INTO image_license (image_id, license_id) VALUES
(1,1),(1,2),(2,2),(3,2),(4,3),(5,2),(6,1),(7,2),(8,3),(9,2),
(10,2),(11,1),(12,2),(13,3),(14,1),(15,2);

-- CARTS
INSERT INTO cart (id, user_id, created_at) VALUES
(1,5,'2025-09-20'), (2,6,'2025-09-22');

-- CART ITEMS
INSERT INTO cartitem (cart_id, image_id) VALUES
(1,1),(1,3),(2,10);

-- ORDERS
INSERT INTO orders (id, user_id, created_at, status, total_amount) VALUES
(1,5,'2025-09-21','completed',21.49),
(2,6,'2025-09-23','completed',26.99),
(3,5,'2025-09-25','completed',20.99);

-- ORDER ITEMS
INSERT INTO order_items (order_id, image_id, license_id, price, quantity) VALUES
-- Order 1
(1,1,2,9.99,1),
(1,3,3,11.50,1),
-- Order 2
(2,10,2,14.00,1),
(2,11,1,12.99,1),
-- Order 3
(3,12,2,9.99,1),
(3,5,2,11.00,1);

-- PAYMENTS
INSERT INTO payments (id, order_id, amount, method, status, paid_at) VALUES
(1,1,21.49,'credit_card','paid','2025-09-21'),
(2,2,26.99,'paypal','paid','2025-09-23'),
(3,3,20.99,'bank_transfer','paid','2025-09-25');
