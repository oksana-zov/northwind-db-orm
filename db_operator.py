import os
import pyodbc
from dotenv import load_dotenv

class ConnectDB:
    """Класс для подключения к SQL Server"""

    @classmethod
    def connect_to_db(cls, driver, server, database, user, password, param=True):
        """
        Устанавливает соединение с базой данных.
        Args: driver: Драйвер ODBC.
              server: Имя сервера.
              database: Имя базы данных.
              user: Логин пользователя.
              password: Пароль пользователя.
              param: Режим автокоммита (по умолчанию True).
        Returns: Объект соединения или None при ошибке.
        """
        connection_string = (
            f"DRIVER={driver};"
            f"SERVER={server};"
            f"DATABASE={database};"
            f"UID={user};"
            f"PWD={password};"
        )
        try:
            conn = pyodbc.connect(connection_string)
            conn.autocommit = param
        except pyodbc.Error as ex:
            print(ex)
            return None
        else:
            return conn


class DBOperator:
    """ORM-класс для управления структурой БД (DDL-операции)"""

    def __init__(self, conn_obj, database_name):
        """
        Инициализация оператора БД.
        Args:
            conn_obj: Активное соединение с БД.
            database_name: Имя текущей базы данных.
        """
        self.conn = conn_obj
        self.cursor = self.conn.cursor()
        self.database_name = database_name

    # Создание БД
    def create_database(self, db_name):
        """Создает новую базу данных на сервере."""
        query = f"CREATE DATABASE [{db_name}]"
        return self.execute_query_conn(query)

    # Удаление БД ---
    def drop_database(self, db_name):
        """Удаляет указанную базу данных."""
        query = f"DROP DATABASE {db_name}"
        return self.execute_query_conn(query)

    # Создание таблицы
    def create_table(self, table_name, **columns):
        """Создает таблицу с указанными колонками."""
        cols_definition = ', '.join([f"[{col}] {dtype}" for col, dtype in columns.items()])
        query = f"CREATE TABLE [{table_name}] ({cols_definition})"
        return self.execute_query_cursor(query)

    # Удаление таблицы
    def drop_table(self, table_name):
        """Удаляет таблицу из базы данных."""
        query = f"DROP TABLE {table_name}"
        return self.execute_query_cursor(query)

    # Методы для выполнения запросов
    def execute_query_conn(self, query):
        try:
            self.conn.execute(query)
        except pyodbc.Error as ex:
            print(ex)
            return False
        else:
            print(f'Запрос успешно выполнен')
            return True

    def execute_query_cursor(self, query):
        try:
            self.cursor.execute(query)
        except pyodbc.Error as ex:
            print(ex)
            return False
        else:
            print("Запрос успешно выполнен")
            return True

    # МЕТОДЫ (для Задания 2)

    def select(self, table_name, **conditions):
        """Выбирает данные из таблиц с заданным условием."""
        try:
            query = f'SELECT * FROM [{table_name}]'
            if conditions:
                # Формируем WHERE col1 = ? AND col2 = ?
                query += ' WHERE ' + ' AND '.join([f'[{col}] = ?' for col in conditions.keys()])
                results = self.cursor.execute(query, tuple(conditions.values()))
            else:
                results = self.cursor.execute(query)
            return results.fetchall()
        except pyodbc.Error as ex:
            print(f"Ошибка SELECT: {ex}")
            return None

    def update(self, table_name, set_data, **conditions):
        """Изменяет запись в таблице."""
        try:
            set_clause = ', '.join([f'[{col}] = ?' for col in set_data.keys()])
            query = f'UPDATE [{table_name}] SET {set_clause}'

            if conditions:
                query += ' WHERE ' + ' AND '.join([f'[{col}] = ?' for col in conditions.keys()])
                # Объединяем значения для SET и значения для WHERE в один кортеж
                values = list(set_data.values()) + list(conditions.values())  # values - отдельно для наглядности
                self.cursor.execute(query, tuple(values))
            else:
                self.cursor.execute(query, tuple(set_data.values()))
            print(f"Запись в таблице '{table_name}' успешно обновлена!")
        except pyodbc.Error as ex:
            print(f"Ошибка UPDATE: {ex}")

    def delete(self, table_name, **conditions):
        """Удаляет запись из таблицы по условиям."""
        try:
            query = f'DELETE FROM [{table_name}]'
            if conditions:
                query += ' WHERE ' + ' AND '.join([f'[{col}] = ?' for col in conditions.keys()])
                self.cursor.execute(query, tuple(conditions.values()))
            else:
                self.cursor.execute(query)
        except pyodbc.Error as ex:
            print(f"Ошибка DELETE: {ex}")
        else:
            print(f'Запрос успешно выполнен')
