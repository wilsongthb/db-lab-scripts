import os
from dotenv import load_dotenv

import MySQLdb
import csv
import lt_admin.utils
import logging
# Load environment variables from .env file in the same folder
env_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path=env_path)

# Read MySQL connection variables
MYSQL_HOST = os.getenv('MYSQL_HOST')
MYSQL_USER = os.getenv('MYSQL_USER')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD')
MYSQL_DATABASE = os.getenv('MYSQL_DATABASE')

logging.basicConfig(filename='resources/debug.log', level=logging.INFO)

# Test MySQL connection
try:
    conn = lt_admin.utils.gen_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT VERSION()")
    version = cursor.fetchone()
    print(f"MySQL version: {version[0]}")
    

    resource_folder = os.path.join(os.path.dirname(__file__), 'resources')
    csv_file_path = os.path.join(resource_folder, 'trab-lab.csv')

    # read file and print each row
    try:
        with open(csv_file_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile)
            next(reader)  # Omitir la cabecera
            for row in reader:
                product_id = lt_admin.utils.DB().get_product_id_by_name(row[1])
                if product_id:
                    print(f"Product '{row[1]}' exists in the database., ID: {product_id}")
                else:
                    # registra producto
                    product_id = lt_admin.utils.DB().insert_product(row[1], row[2])
                    print(f"Inserted product '{row[1]}' into the database., ID: {product_id}")
                # REVISION SI EL PAR product_id, supplier_id no existe en log_supplier_products
                print(f"prodId {product_id} y supplier_id {row[0]}")
                cursor.execute("""
                    SELECT id FROM log_supplier_products
                    WHERE product_id = %s AND supplier_id = %s
                """, (product_id, row[0]))
                result = cursor.fetchone()
                if result:
                    print(f"Entry for product_id {product_id} and supplier_id {row[0]} already exists in log_supplier_products.")
                    # actualiza precio en log_supplier_products
                    query = """
                        UPDATE log_supplier_products
                        SET price = %s, enable = 1, updated_at=CURRENT_TIMESTAMP
                        WHERE id = %s"""
                    cursor.execute(query, (row[2], result[0]))
                    conn.commit()
                    print("actualizado precio de lab")
                else:
                    # registra en log_supplier_products
                    query = """
                    INSERT INTO log_supplier_products
                        (product_id, supplier_id, price, user_id, money_code, created_at, updated_at)
                        VALUES (%s, %s, %s, 1, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)"""
                    cursor.execute(query, (product_id, row[0], row[2]))
                    conn.commit()
                    print("insertado product de lab")
                
    except FileNotFoundError:
        print(f"File not found: {csv_file_path}")

    cursor.close()
    conn.close()
except MySQLdb.Error as err:
    print(f"Connection failed: {err}")
