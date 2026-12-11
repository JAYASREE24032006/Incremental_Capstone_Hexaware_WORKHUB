import threading
from contextlib import contextmanager

from exception.errors import DatabaseError
from util.db_connection import DBConnection


class NoOpContext:

    @contextmanager
    def transaction(self):
        yield

    def get_connection(self):
        return None


class DatabaseContext:

    def __init__(self):
        self._local = threading.local()

    def _transaction_connection(self):
        return getattr(self._local, 'tx', None)

    def _acquire(self):
        tx = self._transaction_connection()
        if tx is not None:
            return tx, False
        if threading.current_thread() is threading.main_thread():
            return DBConnection.get_connection(), False
        return DBConnection.new_connection(), True

    def get_connection(self):
        return DBConnection.get_connection()

    def execute(self, sql, params=(), read=False):
        conn, owned = self._acquire()
        in_tx = self._transaction_connection() is not None
        try:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            if read:
                result = cursor.fetchall()
            elif sql.lstrip().upper().startswith('INSERT'):
                result = cursor.lastrowid
            else:
                result = cursor.rowcount
            cursor.close()
            if not in_tx:
                conn.commit()
            return result
        except Exception as e:
            if not in_tx:
                conn.rollback()
            raise DatabaseError(str(e)) from e
        finally:
            if owned:
                conn.close()

    @contextmanager
    def transaction(self):
        if self._transaction_connection() is not None:
            yield
            return
        conn, owned = self._acquire()
        self._local.tx = conn
        try:
            yield
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self._local.tx = None
            if owned:
                conn.close()
