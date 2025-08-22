import mysql.connector
from src.config import settings

def get_conn():
    return mysql.connector.connect(**settings.MYSQL)

def exec_many(sql, rows):
    with get_conn() as cn, cn.cursor() as cur:
        cur.executemany(sql, rows)
        cn.commit()

def fetch_all(sql, params=None):
    with get_conn() as cn, cn.cursor(dictionary=True) as cur:
        cur.execute(sql, params or ())
        return cur.fetchall()
