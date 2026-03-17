import mysql.connector
from config import *
from typing import List, Tuple
import logging
import os

# ================== LOGGING ==================

os.makedirs("logs", exist_ok=True)

# DB LOGGER
db_logger = logging.getLogger("db_logger")
db_logger.setLevel(logging.INFO)

d_handler = logging.FileHandler("logs/db.log", encoding="utf-8")
d_handler.setFormatter(logging.Formatter("%(asctime)s - %(message)s"))

db_logger.handlers.clear()
db_logger.addHandler(d_handler)
db_logger.propagate = False


# QUERY LOGGER
query_logger = logging.getLogger("query_logger")
query_logger.setLevel(logging.INFO)

q_handler = logging.FileHandler("logs/query.log", encoding="utf-8")
q_handler.setFormatter(logging.Formatter("%(message)s"))

query_logger.handlers.clear()
query_logger.addHandler(q_handler)
query_logger.propagate = False


# ================== CONNECTION ==================

def make_connection():
    return mysql.connector.connect(**DB_CONFIG)


# ================== CREATE TABLE ==================

def create_table(cursor, TABLE_NAME):

    cursor.execute(f"""
    CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
        id INT AUTO_INCREMENT PRIMARY KEY,
        Restaurant_Name VARCHAR(100),
        Res_Id VARCHAR(200) UNIQUE,
        Phone_No VARCHAR(200),
        Full_Address VARCHAR(500),
        Street_address VARCHAR(500),
        City VARCHAR(200),
        Country VARCHAR(100),
        Region VARCHAR(100),
        Pincode VARCHAR(50),
        Timing VARCHAR(400),
        ETA VARCHAR(100),
        Map VARCHAR(100),
        Dining_Modes LONGTEXT,
        Cuisions LONGTEXT,
        Category LONGTEXT,
        Currency VARCHAR(10)
    )
    """)


# ================== INSERT ==================

def insert_into_db(cursor, con, parsed_batch: List[dict], TABLE_NAME):

    if not parsed_batch:
        return

    try:
        cols = list(parsed_batch[0].keys())

        # ✅ IMPORTANT FIX: ensure consistent column order
        values = [
            tuple(row.get(col) for col in cols)
            for row in parsed_batch
        ]

        col_str = ", ".join(cols)
        placeholders = ", ".join(["%s"] * len(cols))

        query = f"""
        INSERT INTO {TABLE_NAME} ({col_str})
        VALUES ({placeholders})
        ON DUPLICATE KEY UPDATE Res_Id = Res_Id
        """

        # log query (batch level)
        query_logger.info(f"  INSERT INTO {TABLE_NAME} ({col_str}) VALUES ({values}) ON DUPLICATE KEY UPDATE Res_Id = Res_Id;")

        cursor.executemany(query, values)
        

        db_logger.info(f"Inserted {len(values)} rows")

    except Exception as e:
        db_logger.error(f"INSERT FAILED: {e}")