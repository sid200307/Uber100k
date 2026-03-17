import sys
import time
import threading
import logging
import os
from queue import Queue, Empty

from config import *
from utils import load_files
from parser import prser
from db import insert_into_db, make_connection, create_table

# ================== LOGGER ==================

os.makedirs("logs", exist_ok=True)

main_logger = logging.getLogger("pipeline_logger")
main_logger.setLevel(logging.INFO)

handler = logging.FileHandler("logs/pipeline.log", encoding="utf-8")
formatter = logging.Formatter(
    "%(asctime)s - %(levelname)s - %(threadName)s - %(message)s"
)
handler.setFormatter(formatter)

main_logger.handlers.clear()
main_logger.addHandler(handler)
main_logger.propagate = False

# ================== QUEUE + SIGNAL ==================

db_queue = Queue(maxsize=10000)
stop_event = threading.Event()

DB_THREADS = DB_THREADS  # from config


# ================== PARSER (SINGLE THREAD) ==================

def run_parser(start, end):

    main_logger.info(f"[PARSER START] {start}-{end}")

    count = 0

    for raw in load_files(DATA_DIR, start, end):

        parsed = prser(raw)

        if parsed and isinstance(parsed, dict):
            db_queue.put(parsed)
            count += 1

    main_logger.info(f"[PARSER DONE] total parsed = {count}")

    stop_event.set()  # 🔥 signal DB threads


# ================== DB WORKER ==================

def db_worker():

    main_logger.info("[DB WORKER START]")

    con = make_connection()
    cursor = con.cursor()

    batch = []

    while True:

        try:
            data = db_queue.get(timeout=1)
        except Empty:
            if stop_event.is_set() and db_queue.empty():
                break
            continue

        batch.append(data)

        
        if len(batch) >= BATCH_SIZE:
            insert_into_db(cursor, con, batch, TABLE_NAME)
            con.commit()
            main_logger.info(f"[INSERT] batch={len(batch)}")
            batch.clear()

        db_queue.task_done()

    # final flush
    if batch:
        insert_into_db(cursor, con, batch, TABLE_NAME)
        con.commit()
        main_logger.info(f"[FINAL INSERT] batch={len(batch)}")

    cursor.close()
    con.close()

    main_logger.info("[DB WORKER END]")


# ================== MAIN ==================

def main():

    if len(sys.argv) < 3:
        print("Usage: python main.py <start> <end>")
        sys.exit(1)

    start = int(sys.argv[1])
    end   = int(sys.argv[2])

    main_logger.info(f"[CONFIG] {start}-{end} | DB_THREADS={DB_THREADS}")

    # ---- CREATE TABLE ----
    con = make_connection()
    cursor = con.cursor()
    create_table(cursor, TABLE_NAME)
    con.commit()
    cursor.close()
    con.close()

    # ---- START DB THREADS ----
    db_threads = []

    for i in range(DB_THREADS):
        t = threading.Thread(target=db_worker, name=f"DB-{i}")
        t.start()
        db_threads.append(t)

    # ---- RUN PARSER (NO THREAD) ----
    st = time.time()

    run_parser(start, end)

    # ---- WAIT FOR DB ----
    for t in db_threads:
        t.join()

    elapsed = round(time.time() - st, 2)

    main_logger.info(f"[FINISHED] Time={elapsed}s")
    print(f"Finished in {elapsed}s")


# ================== ENTRY ==================

if __name__ == "__main__":
    main()