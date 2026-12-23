CREATE DATABASE IF NOT EXISTS tempat_nugas CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE tempat_nugas;
CREATE TABLE users (id INT AUTO_INCREMENT PRIMARY KEY, username VARCHAR(30) NOT NULL UNIQUE, password_hash VARCHAR(200) NOT NULL, role VARCHAR(10) NOT NULL DEFAULT 'mahasiswa') ENGINE=InnoDB;
CREATE TABLE tempat (id INT AUTO_INCREMENT PRIMARY KEY, nama VARCHAR(100) NOT NULL UNIQUE, alamat VARCHAR(200) NOT NULL, jam_buka VARCHAR(30) NOT NULL, harga INT NOT NULL, wifi BOOLEAN NOT NULL, colokan BOOLEAN NOT NULL) ENGINE=InnoDB;
CREATE TABLE ulasan (id INT AUTO_INCREMENT PRIMARY KEY, user_id INT NOT NULL, tempat_id INT NOT NULL, rating INT NOT NULL CHECK (rating BETWEEN 1 AND 5), komentar VARCHAR(300) NOT NULL, UNIQUE (user_id, tempat_id), FOREIGN KEY (user_id) REFERENCES users(id), FOREIGN KEY (tempat_id) REFERENCES tempat(id) ON DELETE CASCADE) ENGINE=InnoDB;
CREATE TABLE favorit (user_id INT NOT NULL, tempat_id INT NOT NULL, PRIMARY KEY (user_id, tempat_id), FOREIGN KEY (user_id) REFERENCES users(id), FOREIGN KEY (tempat_id) REFERENCES tempat(id) ON DELETE CASCADE) ENGINE=InnoDB;
CREATE TABLE audit_log (id INT AUTO_INCREMENT PRIMARY KEY, ip_address VARCHAR(45) NOT NULL, endpoint VARCHAR(200) NOT NULL, status_code INT NOT NULL, waktu DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB;
INSERT INTO tempat (nama, alamat, jam_buka, harga, wifi, colokan) VALUES
('Kopi Kenangan', 'Samata', '24 jam', 19000, 1, 1),
('Ethnos', 'Samata', '09.30-02.30', 20000, 1, 1),
('Zhaka', 'Samata', '10.00-23.00', 16000, 1, 1),
('Real Donut & Coffee', 'Samata', '10.00-00.00', 20000, 1, 1),
('Goal Cafe & Billiard', 'Paccinongang', '10.00-00.00', 20000, 1, 1),
('Fore', 'Citraland Celebes', '10.00-23.00', 23000, 1, 1),
('Yotta Signature', 'Hertasning', '24 jam', 19000, 1, 1),
('Cafe Tedu', 'Jl. Waduk Antang', '10.00-23.00', 17000, 1, 1),
('Rumah Waduk', 'Jl. Waduk Antang', '13.00-23.00', 18000, 1, 1),
('Home Thai Tea', 'Mawang', '10.00-23.00', 18000, 1, 1);
