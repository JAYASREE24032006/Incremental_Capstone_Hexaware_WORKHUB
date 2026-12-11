import threading
from urllib.parse import unquote, urlparse

from exception.errors import DatabaseError
from util.property_util import PropertyUtil


class DBConnection:
    connection = None
    _lock = threading.Lock()

    @staticmethod
    def _connect():
        import mysql.connector
        url = urlparse(PropertyUtil.get_property_string())
        try:
            return mysql.connector.connect(host=url.hostname, port=url.port, user=unquote(url.username or ''),
                                           password=unquote(url.password or ''), database=url.path.lstrip('/'))
        except mysql.connector.Error as e:
            raise DatabaseError(f'Cannot connect to MySQL: {e}') from e

    @staticmethod
    def get_connection():
        with DBConnection._lock:
            if DBConnection.connection is None or not DBConnection.connection.is_connected():
                DBConnection.connection = DBConnection._connect()
            return DBConnection.connection

    @staticmethod
    def new_connection():
        return DBConnection._connect()

    @staticmethod
    def close():
        with DBConnection._lock:
            if DBConnection.connection is not None:
                try:
                    DBConnection.connection.close()
                finally:
                    DBConnection.connection = None
