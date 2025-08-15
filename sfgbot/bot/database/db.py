import mysql.connector
from config import DB_CONFIG

class Database:
    def __init__(self):
        self.connection = mysql.connector.connect(**DB_CONFIG)
        self.cursor = self.connection.cursor(dictionary=True)

    def register_user(self, user_id, telegram_id, phone):
        query = """
        INSERT INTO users (user_id, telegram_id, phone)
        VALUES (%s, %s, %s)
        """
        self.cursor.execute(query, (user_id, telegram_id, phone))
        self.connection.commit()

    def update_user(self, user_id, field, value):
        query = f"UPDATE users SET {field} = %s WHERE user_id = %s"
        self.cursor.execute(query, (value, user_id))
        self.connection.commit()

    def get_user(self, user_id):
        query = "SELECT * FROM users WHERE user_id = %s"
        self.cursor.execute(query, (user_id,))
        return self.cursor.fetchone()

    def is_user_fully_registered(self, user_id):
        query = "SELECT * FROM users WHERE user_id = %s AND full_name IS NOT NULL AND email IS NOT NULL"
        self.cursor.execute(query, (user_id,))
        return bool(self.cursor.fetchone())

    def get_categories(self):
        query = "SELECT * FROM categories"
        self.cursor.execute(query)
        return self.cursor.fetchall()

    def get_products_by_category(self, category_id):
        query = "SELECT * FROM products WHERE category_id = %s"
        self.cursor.execute(query, (category_id,))
        return self.cursor.fetchall()

    def get_product(self, product_id):
        query = "SELECT * FROM products WHERE id = %s"
        self.cursor.execute(query, (product_id,))
        return self.cursor.fetchone()

    def add_to_cart(self, user_id, product_id, quantity):
        query = """
        INSERT INTO cart_items (user_id, product_id, quantity)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE quantity = %s
        """
        self.cursor.execute(query, (user_id, product_id, quantity, quantity))
        self.connection.commit()

    def get_cart(self, user_id):
        query = """
        SELECT ci.*, p.name, p.price, p.stock_quantity
        FROM cart_items ci
        JOIN products p ON ci.product_id = p.id
        WHERE ci.user_id = %s
        """
        self.cursor.execute(query, (user_id,))
        return self.cursor.fetchall()

    def update_cart_quantity(self, cart_item_id, quantity):
        query = "UPDATE cart_items SET quantity = %s WHERE id = %s"
        self.cursor.execute(query, (quantity, cart_item_id))
        self.connection.commit()

    def remove_from_cart(self, cart_item_id):
        query = "DELETE FROM cart_items WHERE id = %s"
        self.cursor.execute(query, (cart_item_id,))
        self.connection.commit()

    def clear_cart(self, user_id):
        query = "DELETE FROM cart_items WHERE user_id = %s"
        self.cursor.execute(query, (user_id,))
        self.connection.commit()

    def reserve_stock(self, product_id, quantity):
        query = """
        UPDATE products SET stock_quantity = stock_quantity - %s
        WHERE id = %s AND stock_quantity >= %s
        """
        self.cursor.execute(query, (quantity, product_id, quantity))
        rows_affected = self.cursor.rowcount
        self.connection.commit()
        return rows_affected > 0

    def create_order(self, user_id, delivery_method, delivery_address, delivery_date=None):
        query = """
        INSERT INTO orders (user_id, delivery_method, delivery_address, delivery_date)
        VALUES (%s, %s, %s, %s)
        """
        self.cursor.execute(query, (user_id, delivery_method, delivery_address, delivery_date))
        order_id = self.cursor.lastrowid
        self.connection.commit()
        return order_id

    def add_order_items(self, order_id, cart_items):
        query = """
        INSERT INTO order_items (order_id, product_id, quantity, price_at_time)
        VALUES (%s, %s, %s, %s)
        """
        for item in cart_items:
            self.cursor.execute(query, (order_id, item['product_id'], item['quantity'], item['price']))
        self.connection.commit()

    def get_orders(self, user_id):
        query = """
        SELECT o.*, oi.product_id, oi.quantity, p.name, p.price
        FROM orders o
        JOIN order_items oi ON o.id = oi.order_id
        JOIN products p ON oi.product_id = p.id
        WHERE o.user_id = %s
        """
        self.cursor.execute(query, (user_id,))
        return self.cursor.fetchall()

    def __del__(self):
        self.cursor.close()
        self.connection.close()

