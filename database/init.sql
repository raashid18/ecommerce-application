CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    description TEXT,
    price NUMERIC(10, 2) NOT NULL,
    stock INT NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS orders (
    id SERIAL PRIMARY KEY,
    product_id INT REFERENCES products(id),
    quantity INT NOT NULL,
    total_price NUMERIC(10, 2) NOT NULL,
    status VARCHAR(30) DEFAULT 'CONFIRMED',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO products (name, description, price, stock)
VALUES
    ('DevOps Hoodie', 'Heavyweight cotton hoodie for late-night deploys', 49.99, 25),
    ('Kubernetes Mug', 'Ceramic mug that never CrashLoopBackOffs', 14.99, 50),
    ('Terraform Sticker Pack', 'Set of 10 waterproof laptop stickers', 9.99, 100)
ON CONFLICT DO NOTHING;

