from dotenv import load_dotenv
import os
load_dotenv()

DB_CONFIG = {
    "user": os.getenv("USER"),
    "password": os.getenv("PASSWORD"),
    "host": os.getenv("HOST"),
    "port": int(os.getenv("PORT")),
    "database": os.getenv("DB"),
}

DATA_DIR=os.getenv('DATA_DIR')
BATCH_SIZE=int(os.getenv('BATCH_SIZE'))
TABLE_NAME="uber_resturant"
DB_THREADS=int(os.getenv("DB_THREADS"))
