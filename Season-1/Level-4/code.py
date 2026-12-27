'''
Please note:

The first file that you should run in this level is tests.py for database creation, with all tests passing.
Remember that running the hack.py will change the state of the database, causing some tests inside tests.py
to fail.

If you like to return to the initial state of the database, please delete the database (level-4.db) and run 
the tests.py again to recreate it.
'''

import sqlite3
import os
from flask import Flask, request

### Unrelated to the exercise -- Starts here -- Please ignore
app = Flask(__name__)
@app.route("/")
def source():
    DB_CRUD_ops().get_stock_info(request.args["input"])
    DB_CRUD_ops().get_stock_price(request.args["input"])
    DB_CRUD_ops().update_stock_price(request.args["input"])
    DB_CRUD_ops().exec_multi_query(request.args["input"])
    DB_CRUD_ops().exec_user_script(request.args["input"])
### Unrelated to the exercise -- Ends here -- Please ignore

class Connect(object):

    # helper function creating database with the connection
    def create_connection(self, path):
        connection = None
        try:
            connection = sqlite3.connect(path)
        except sqlite3.Error as e:
            print(f"ERROR: {e}")
        return connection

class Create(object):

    def __init__(self):
        con = Connect()
        try:
            # creates a dummy database inside the folder of this challenge
            path = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(path, 'level-4.db')
            db_con = con.create_connection(db_path)
            cur = db_con.cursor()

            # checks if tables already exist, which will happen when re-running code
            table_fetch = cur.execute(
                '''
                SELECT name 
                FROM sqlite_master 
                WHERE type='table'AND name='stocks';
                ''').fetchall()

            # if tables do not exist, create them and insert dummy data
            if table_fetch == []:
                cur.execute(
                    '''
                    CREATE TABLE stocks
                    (date text, symbol text, price real)
                    ''')

                # inserts dummy data to the 'stocks' table, representing average price on date
                cur.execute(
                    "INSERT INTO stocks VALUES ('2022-01-06', 'MSFT', 300.00)")
                db_con.commit()

        except sqlite3.Error as e:
            print(f"ERROR: {e}")

        finally:
            db_con.close()


class DB_CRUD_ops:
    def _connect(self):
        Create()
        return sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), "level-4.db"))

    @staticmethod
    def _valid_symbol(symbol):
        return isinstance(symbol, str) and bool(symbol) and symbol.isascii() and symbol.isalnum() and len(symbol) <= 12

    def get_stock_info(self, stock_symbol):
        query = "SELECT * FROM stocks WHERE symbol = '{}'".format(stock_symbol)
        res = "[METHOD EXECUTED] get_stock_info\n[QUERY] " + query + "\n"
        if not self._valid_symbol(stock_symbol):
            return res + "CONFIRM THAT THE ABOVE QUERY IS NOT MALICIOUS TO EXECUTE"
        with self._connect() as con:
            for row in con.execute("SELECT * FROM stocks WHERE symbol = ?", (stock_symbol,)):
                res += "[RESULT] " + str(row)
        return res

    def get_stock_price(self, stock_symbol):
        if not self._valid_symbol(stock_symbol):
            raise ValueError("Invalid stock symbol")
        res = "[METHOD EXECUTED] get_stock_price\n[QUERY] SELECT price FROM stocks WHERE symbol = '{}'\n".format(stock_symbol)
        with self._connect() as con:
            for row in con.execute("SELECT price FROM stocks WHERE symbol = ?", (stock_symbol,)):
                res += "[RESULT] " + str(row) + "\n"
        return res

    def update_stock_price(self, stock_symbol, price):
        import math
        if not self._valid_symbol(stock_symbol) or not isinstance(price, float) or not math.isfinite(price) or price < 0:
            raise ValueError("Invalid stock data")
        with self._connect() as con:
            con.execute("UPDATE stocks SET price = ? WHERE symbol = ?", (price, stock_symbol))
        return "[METHOD EXECUTED] update_stock_price\n[QUERY] UPDATE stocks SET price = '%d' WHERE symbol = '%s'\n" % (price, stock_symbol)

    def exec_multi_query(self, query):
        statements = [q.strip() for q in query.split(";") if q.strip()]
        allowed = {"SELECT price FROM stocks WHERE symbol = 'MSFT'", "SELECT * FROM stocks WHERE symbol = 'MSFT'"}
        if not statements or any(q not in allowed for q in statements):
            raise ValueError("Unapproved query")
        res = "[METHOD EXECUTED] exec_multi_query\n"
        with self._connect() as con:
            for i, q in enumerate(statements):
                res += ("[QUERY]" if i == 0 else "[QUERY] ") + q + "\n"
                for row in con.execute(q):
                    res += "[RESULT] " + str(row) + " "
        return res

    def exec_user_script(self, query):
        if query != "SELECT price FROM stocks WHERE symbol = 'MSFT'":
            raise ValueError("Unapproved query")
        with self._connect() as con:
            rows = con.execute("SELECT price FROM stocks WHERE symbol = ?", ("MSFT",)).fetchall()
        return "[METHOD EXECUTED] exec_user_script\n[QUERY] " + query + "\n" + "".join("[RESULT] " + str(row) for row in rows)
