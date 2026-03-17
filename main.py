import sys
import time
import threading
from pprint import pprint

from config import *
from utils import load_files
from parser import prser
from db import insert_into_db, make_connection, create_table


def process_chunk(chunk_start, chunk_end,con,cursor):

    st = time.time()

   
   

    parsed_batch = []

    for raw_json in load_files(DATA_DIR, chunk_start, chunk_end):

        try:
            parsed = prser(raw_json)

        except Exception as e:
            print("Parser Error:", e)
            continue

        if not parsed:
            continue

        parsed_batch.append(parsed)

        if len(parsed_batch) >= 500:
            insert_into_db(cursor, con, parsed_batch, TABLE_NAME)
            parsed_batch.clear()

    if parsed_batch:
        insert_into_db(cursor, con, parsed_batch, TABLE_NAME)

    cursor.close()
    con.close()

    print(f"Thread completed for {chunk_start} to{chunk_end} in ", time.time() - st)


def main():

    srt = int(sys.argv[1])
    lt = int(sys.argv[2])
    con = make_connection()
    cursor = con.cursor()

    create_table(cursor, TABLE_NAME)
    total_files = lt - srt
    chunk_size = total_files // total_threads

    threads = []

    start_time = time.time()

    for i in range(total_threads):

        chunk_start = srt + i * chunk_size
        chunk_end = lt if i == total_threads - 1 else chunk_start + chunk_size

        t = threading.Thread(
            target=process_chunk,
            args=(chunk_start, chunk_end,con,cursor)
        )

        threads.append(t)

    for t in threads:
        t.start()

    for t in threads:
        t.join()

    print(f"Total Time for batch {srt} to {lt} is {time.time() - start_time}")


if __name__ == "__main__":
    main()