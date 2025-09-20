import os
from dotenv import load_dotenv

import MySQLdb
import csv

# Load environment variables from .env file in the same folder
env_path = os.path.join(os.path.dirname(__file__), '../.env')
load_dotenv(dotenv_path=env_path)

# Read MySQL connection variables
MYSQL_HOST = os.getenv('MYSQL_HOST')
MYSQL_USER = os.getenv('MYSQL_USER')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD')
MYSQL_DATABASE = os.getenv('MYSQL_DATABASE')

def gen_conn():
    return MySQLdb.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        passwd=MYSQL_PASSWORD,
        db=MYSQL_DATABASE
    )


class DB:
    def __init__(self):
        self.conn = gen_conn()
        self.cursor = self.conn.cursor()

    def close(self):
        self.cursor.close()
        self.conn.close()
    
    def check_product_exists(self, product_name):
        query = "SELECT COUNT(*) FROM str_products WHERE name = %s"
        self.cursor.execute(query, (product_name,))
        result = self.cursor.fetchone()
        return result[0] > 0

    def get_product_id_by_name(self, product_name):
        query = "SELECT id FROM str_products WHERE name = %s"
        self.cursor.execute(query, (product_name,))
        result = self.cursor.fetchone()
        return result[0] if result else None
    
    def update_product_price(self, product_id, new_price):
        query = "UPDATE str_products SET price = %s WHERE id = %s"
        self.cursor.execute(query, (new_price, product_id))
        self.conn.commit()

    def insert_product(self, name, price):
        query = """
            INSERT INTO str_products (name, unit_price, type_id, user_id, money_code, adds)
            VALUES (%s, %s, 1, 1, 1, '{}')
        """
        self.cursor.execute(query, (name, price))
        self.conn.commit()
        return self.cursor.lastrowid
