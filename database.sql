CREATE DATABASE IF NOT EXISTS ethrift_db;
USE ethrift_db;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    is_admin BOOLEAN NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    category ENUM('Male', 'Female', 'Unisex') NOT NULL,
    size VARCHAR(10) NOT NULL,
    image_url VARCHAR(255) NOT NULL,
    rating DECIMAL(3, 1) DEFAULT 4.5,
    stock INT NOT NULL DEFAULT 10
);

CREATE TABLE cart (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

CREATE TABLE orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    payment_method VARCHAR(50) NOT NULL,
    transaction_id VARCHAR(255) NOT NULL,
    status VARCHAR(50) DEFAULT 'Order Confirmed',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE order_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- Default admin user (password: admin123)
INSERT INTO `users` (`username`, `email`, `password`, `is_admin`) VALUES
('admin', 'admin@ethrift.com', '$2b$12$EixZaYVK1343AEJvYwQyUe52mJc0B6d24dQ2qjA7W./yO5goLgT4e', 1);

-- Sample Products (In-built dresses)
INSERT INTO `products` (`name`, `description`, `price`, `category`, `size`, `image_url`, `rating`, `stock`) VALUES
('Classic Denim Jacket', 'A timeless denim jacket perfect for all seasons. Made with high-quality, durable denim.', 2999.00, 'Unisex', 'M', 'https://images.unsplash.com/photo-1543087903-1ac2ec7aa8c5?q=80&w=1974&auto=format&fit=crop', 4.8, 15),
('Floral Summer Dress', 'A light and breezy floral dress, ideal for warm summer days. Features a comfortable fit and vibrant pattern.', 1499.00, 'Female', 'S', 'https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?q=80&w=1974&auto=format&fit=crop', 4.6, 20),
('Men\'s Oxford Shirt', 'A crisp, white Oxford shirt that is a staple for any man\'s wardrobe. Perfect for formal or casual wear.', 1799.00, 'Male', 'L', 'https://images.unsplash.com/photo-1603252109360-704952e4a259?q=80&w=1974&auto=format&fit=crop', 4.9, 25),
('High-Waisted Jeans', 'Comfortable and stylish high-waisted jeans that flatter any figure. Made from stretchable denim.', 2499.00, 'Female', 'M', 'https://images.unsplash.com/photo-1604176354204-9268737828e4?q=80&w=1974&auto=format&fit=crop', 4.7, 18),
('Graphic Print T-Shirt', 'A cool and casual t-shirt with a unique graphic print. Made from 100% soft cotton.', 999.00, 'Unisex', 'M', 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?q=80&w=1974&auto=format&fit=crop', 4.5, 30),
('Comfortable Joggers', 'Soft and comfortable joggers perfect for lounging or a casual day out. Features an adjustable waistband.', 1599.00, 'Male', 'L', 'https://images.unsplash.com/photo-1552902019-24d782b13a28?q=80&w=1974&auto=format&fit=crop', 4.8, 22);