import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv
from rules import DAYS
from db import get_active_watches
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row) # Return the factory that build each row as dict i.e row["id"], if row_factory = namedtuple_row -> row[0] 




from core import find_slots
w = get_active_watches()[3]
print(w['name'], find_slots(w, w['party_size']))