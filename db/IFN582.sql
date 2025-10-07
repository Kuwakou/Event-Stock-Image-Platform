CREATE DATABASE IF NOT EXISTS IFN582;
USE IFN582;

-- Users
CREATE TABLE User (
  id INT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(100) UNIQUE NOT NULL,
  passwordHash VARCHAR(255),
  role ENUM('admin', 'vendor', 'customer') NOT NULL,
  createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
  updatedAt DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- EVENTS 
CREATE TABLE Event (
  id INT PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  eventDate DATE,
  location VARCHAR(255),
  description TEXT,
  createdAt DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- IMAGE
CREATE TABLE Image (
  id INT PRIMARY KEY,
  title VARCHAR(255) NOT NULL,
  description TEXT,
  resolution VARCHAR(50),
  format VARCHAR(10),
  uploadedAt DATE,
  price DECIMAL(10,2),
  eventId INT,
  uploaderId INT,
  FOREIGN KEY (eventId) REFERENCES Event(id) ON DELETE SET NULL,
  FOREIGN KEY (uploaderId) REFERENCES User(id) ON DELETE SET NULL
);

-- TAG
CREATE TABLE Tag (
  id INT PRIMARY KEY,
  name VARCHAR(100) UNIQUE NOT NULL
);

-- IMAGE TAG (To handle many-to-many relationship)
CREATE TABLE ImageTag (
  imageId INT,
  tagId INT,
  addedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (imageId, tagId),
  FOREIGN KEY (imageId) REFERENCES Image(id) ON DELETE CASCADE,
  FOREIGN KEY (tagId) REFERENCES Tag(id) ON DELETE CASCADE
);

-- LICENSE 
CREATE TABLE License (
  id INT PRIMARY KEY,
  type VARCHAR(50) NOT NULL,
  terms TEXT
);

-- IMAGE LICENSE (To handle many-to-many relationship)
CREATE TABLE ImageLicense (
  imageId INT,
  licenseId INT,
  priceOverride DECIMAL(10,2),
  PRIMARY KEY (imageId, licenseId),
  FOREIGN KEY (imageId) REFERENCES Image(id) ON DELETE CASCADE,
  FOREIGN KEY (licenseId) REFERENCES License(id) ON DELETE CASCADE
); 

-- CART 
CREATE TABLE Cart (
  id INT PRIMARY KEY,
  userId INT UNIQUE,
  createdAt DATETIME,
  FOREIGN KEY (userId) REFERENCES User(id) ON DELETE CASCADE
);

-- CART ITEMS
-- CREATE TABLE CartItem (
--   cartId INT,
--   imageId INT,
--   addedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
--   PRIMARY KEY (cartId, imageId),
--   FOREIGN KEY (cartId) REFERENCES Cart(id) ON DELETE CASCADE,
--   FOREIGN KEY (imageId) REFERENCES Image(id) ON DELETE CASCADE
-- ); 

-- RECREATE CART ITEMS
DROP TABLE IF EXISTS CartItem;
CREATE TABLE CartItem (
  cartId INT NOT NULL,
  imageId INT NOT NULL,
  addedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (cartId, imageId),
  FOREIGN KEY (cartId) REFERENCES Cart(id) ON DELETE CASCADE,
  FOREIGN KEY (imageId) REFERENCES Image(id) ON DELETE CASCADE
);

-- ORDER
CREATE TABLE `Order` (
  id INT PRIMARY KEY,
  userId INT,
  createdAt DATETIME,
  status VARCHAR(50),
  totalAmount DECIMAL(10,2),
  FOREIGN KEY (userId) REFERENCES User(id) ON DELETE CASCADE
);

-- ORDER ITEMS
-- CREATE TABLE OrderItem (
--   orderId INT,
--   imageId INT NULL,
--   licenseId INT NULL,
--   vendorId INT NULL,
--   eventId INT NULL,
--   bookingDatetime DATETIME NULL,
--   durationHours FLOAT NULL,
--   location VARCHAR(255) NULL,
--   rental_start DATE NULL,
--   rental_end DATE NULL,
--   delivery_address VARCHAR(255) NULL,
--   price DECIMAL(10,2),
--   quantity INT DEFAULT 1,
--   PRIMARY KEY (orderId, imageId, licenseId),
--   FOREIGN KEY (orderId) REFERENCES `Order`(id) ON DELETE CASCADE,
--   FOREIGN KEY (imageId) REFERENCES Image(id) ON DELETE SET NULL,
--   FOREIGN KEY (licenseId) REFERENCES License(id) ON DELETE SET NULL,
--   FOREIGN KEY (vendorId) REFERENCES User(id) ON DELETE SET NULL,
--   FOREIGN KEY (eventId) REFERENCES Event(id) ON DELETE SET NULL
-- ); -- 

-- RECREATE ORDER ITEMS
DROP TABLE IF EXISTS OrderItem;
CREATE TABLE OrderItem (
  id INT AUTO_INCREMENT PRIMARY KEY,
  orderId INT NOT NULL,
  imageId INT NULL,
  licenseId INT NULL,
  vendorId INT NULL,
  eventId INT NULL,
  bookingDatetime DATETIME NULL,
  durationHours FLOAT NULL,
  location VARCHAR(255) NULL,
  rental_start DATE NULL,
  rental_end DATE NULL,
  delivery_address VARCHAR(255) NULL,
  price DECIMAL(10,2),
  quantity INT DEFAULT 1,
  FOREIGN KEY (orderId) REFERENCES `Order`(id) ON DELETE CASCADE,
  FOREIGN KEY (imageId) REFERENCES Image(id) ON DELETE SET NULL,
  FOREIGN KEY (licenseId) REFERENCES License(id) ON DELETE SET NULL,
  FOREIGN KEY (vendorId) REFERENCES User(id) ON DELETE SET NULL,
  FOREIGN KEY (eventId) REFERENCES Event(id) ON DELETE SET NULL
);

-- PAYMENT
CREATE TABLE Payment (
  id INT PRIMARY KEY,
  orderId INT,
  amount DECIMAL(10,2),
  method VARCHAR(50),
  status VARCHAR(50),
  paidAt DATE,
  FOREIGN KEY (orderId) REFERENCES `Order`(id) ON DELETE CASCADE
);

-- INSERT SAMPLE DATA
-- USERS 
INSERT INTO User (id, name, email, role) VALUES
(1, 'Ada Admin', 'ada.admin@example.com', 'admin'),
(2, 'Nolan Admin', 'nolan.admin@example.com', 'admin'),
(3, 'Vera Vendor', 'vera.vendor@example.com', 'vendor'),
(4, 'Omar Vendor', 'omar.vendor@example.com', 'vendor'),
(5, 'Chloe Customer', 'chloe.customer@example.com', 'customer'),
(6, 'Ben Customer', 'ben.customer@example.com', 'customer');

-- EVENTS
INSERT INTO Event (id, name, eventDate, location, description) VALUES
(1, 'Brisbane Festival', '2025-09-07', 'South Bank, Brisbane', 'City-wide cultural festival featuring music and fireworks.'),
(2, 'QUT Open Day', '2025-08-10', 'QUT Gardens Point', 'University open day with campus tours.'),
(3, 'Riverfire', '2025-09-28', 'Brisbane River', 'Fireworks and drone show over the river.');

-- TAGS
INSERT INTO Tag (id, name) VALUES
(1, 'nature'), (2, 'architecture'), (3, 'event'),(4, 'night'), (5, 'day'), (6, 'festival');

-- LICENSES
INSERT INTO License (id, type, terms) VALUES
(1, 'non-commercial', 'Personal use only; no redistribution.'),
(2, 'commercial', 'Commercial use allowed with attribution.'),
(3, 'editorial', 'Editorial use in news and blogs only.');

-- IMAGES
INSERT INTO Image (id, title, description, resolution, format, uploadedAt, price, eventId, uploaderId) VALUES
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

-- IMAGE TAGS
INSERT INTO ImageTag (imageId, tagId) VALUES
(1,1),(1,5),(2,2),(2,4),(3,3),(4,3),(4,4),(5,2),(6,1),(7,2),
(8,3),(9,3),(9,4),(10,3),(10,4),(11,1),(12,2),(13,3),(14,1),(15,2);

-- IMAGE LICENSES
INSERT INTO ImageLicense (imageId, licenseId) VALUES
(1,1),(1,2),(2,2),(3,2),(4,3),(5,2),(6,1),(7,2),(8,3),(9,2),
(10,2),(11,1),(12,2),(13,3),(14,1),(15,2);

-- CARTS
INSERT INTO Cart (id, userId, createdAt) VALUES
(1,5,'2025-09-20'), (2,6,'2025-09-22');

-- CARTS ITEMS
INSERT INTO CartItem (cartId, imageId) VALUES
(1,1),(1,3),(2,10);

-- ORDERS
INSERT INTO `Order` (id, userId, createdAt, status, totalAmount) VALUES
(1,5,'2025-09-21','completed',21.49),
(2,6,'2025-09-23','completed',250.0),
(3,5,'2025-09-25','completed',120.0);

-- ORDER ITEMS
INSERT INTO OrderItem (orderId, imageId, licenseId, price, quantity) VALUES
(1,1,2,9.99,1),
(1,3,3,11.5,1);

-- ORDER 2 = Event Booking
INSERT INTO OrderItem (orderId, vendorId, eventId, bookingDatetime, durationHours, location, price)
VALUES (2,4,3,'2025-10-05 16:00:00',2,'Kangaroo Point Cliffs',250.0);

-- ORDER 3 = Rental Delivery
INSERT INTO OrderItem (orderId, imageId, rental_start, rental_end, delivery_address, price)
VALUES (3,12,'2025-10-01','2025-10-31','123 Riverside Ave, South Brisbane QLD',120.0);

-- PAYMENTS
INSERT INTO Payment (id, orderId, amount, method, status, paidAt) VALUES
(1,1,21.49,'credit_card','paid','2025-09-21'),
(2,2,250.0,'bank_transfer','paid','2025-09-23'),
(3,3,120.0,'paypal','paid','2025-09-25');







