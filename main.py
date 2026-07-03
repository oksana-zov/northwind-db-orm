import os
import pyodbc
from dotenv import load_dotenv

from db_operator import ConnectDB, DBOperator
from csv_reader import CSVReader

# Загрузка переменных окружения
load_dotenv()

SERVER = os.getenv('MS_SQL_SERVER')
DATABASE = os.getenv('MS_SQL_DATABASE')
PAD_DATABASE = os.getenv('MS_SQL_PAD_DATABASE')
USER = os.getenv('MS_SQL_USER')
PASSWORD = os.getenv('MS_SQL_KEY')
DRIVER = os.getenv('MS_SQL_DRIVER')

# ЗАДАНИЕ 1

# Создание базы данных
pad_conn = ConnectDB.connect_to_db(DRIVER, SERVER, PAD_DATABASE, USER, PASSWORD)

if pad_conn:
    operator = DBOperator(pad_conn, PAD_DATABASE)
    operator.create_database(DATABASE)
    pad_conn.close()
else:
    print("Что-то пошло не так")
    exit()

# Создание таблиц (минимум 4 колонки)
main_conn = ConnectDB.connect_to_db(DRIVER, SERVER, DATABASE, USER, PASSWORD)
main_operator = DBOperator(main_conn, DATABASE)


main_operator.drop_table('orders_data')
main_operator.drop_table('customers_data')
main_operator.drop_table('employees_data')

# Таблица "Данные Клиентов"
main_operator.create_table('customers_data',
                      customer_id='nvarchar(10) PRIMARY KEY',
                      company_name='nvarchar(100) NOT NULL',
                      contact_name='nvarchar(50) NOT NULL'
                      )

# Таблица "Данные сотрудников"
main_operator.create_table('employees_data',
                      employee_id='int PRIMARY KEY',
                      first_name='nvarchar(100) NOT NULL',
                      last_name='nvarchar(100) NOT NULL',
                      title='nvarchar(100) NOT NULL',
                      birth_date='date NOT NULL',
                      notes='nvarchar(1000) NOT NULL'
                      )

# Таблица "Данные о заказах"
main_operator.create_table('orders_data',
                      order_id='int PRIMARY KEY',
                      customer_id='nvarchar(10) NOT NULL REFERENCES customers_data(customer_id)',
                      employee_id=' int NOT NULL REFERENCES employees_data(employee_id)',
                      order_date='date NOT NULL',
                      ship_city='nvarchar(100) NOT NULL'
                      )

# ЗАДАНИЕ 2
# Получаем список сотрудников из CSV для Таблицы "Данные сотрудников"
employees_list = CSVReader.read_csv('data/employees_data.csv')

#к данным по employee добавляем id
#(значения id для каждого должны быть уникальны)

for i in range(1, len(employees_list) + 1):
    # Берем запись по индексу (i-1, так как список начинается с 0)
    employee = employees_list[i - 1]
    employee['employee_id'] = i

    # Формируем SQL- запрос
    query = f"""INSERT INTO employees_data 
            (employee_id, first_name, last_name, title, birth_date, notes)
            VALUES 
            ({i}, N'{employee['first_name']}', N'{employee['last_name']}', 
            N'{employee['title']}', '{employee['birth_date']}', N'{employee['notes']}')"""

    try:
        main_operator.cursor.execute(query)
        print(f"Сотрудник {i} добавлен")
    except Exception as e:
        print(f"Ошибка на записи {i}: {e}")

# Получаем список клиентов из CSV для Таблицы "Данные Клиентов"
customers_list = CSVReader.read_csv('data/customers_data.csv')

for customer in customers_list:
    query = """INSERT INTO customers_data 
              (customer_id, company_name, contact_name)
              VALUES (?, ?, ?)"""
    # Значения отдельно, т.к. первый раз не сработало, загрузился не весь список, делаю такой вариант, чтобы база данных сама подставила значение
    values = (
        customer['customer_id'],
        customer['company_name'],
        customer['contact_name'])

    try:
        main_operator.cursor.execute(query, values)
        print(f"Клиент {customer['customer_id']} добавлен")
    except Exception as e:
        print(f"Ошибка: {e}")

# Получаем список заказов из CSV для Таблицы "Данные о заказах"
orders_list = CSVReader.read_csv('data/orders_data.csv')

for order in orders_list:
    query = """INSERT INTO orders_data 
              (order_id, customer_id, employee_id, order_date, ship_city)
              VALUES (?, ?, ?, ?, ?)"""
    # Значения отдельно, чтобы база данных сама подставила значение
    values = (
        order['order_id'],
        order['customer_id'],
        order['employee_id'],
        order['order_date'],
        order['ship_city'])

    try:
        main_operator.cursor.execute(query, values)
        print(f"Заказ {order['order_id']} добавлен")
    except Exception as e:
        print(f"Ошибка: {e}")



print("********  ЗАПРОСЫ ********")
print("1 ЗАПРОС. Получить данные из таблиц с заданным условием")
# ПОИСК СОТРУДНИКОВ ПО ДОЛЖНОСТИ - 'Sales Representative'

employees = main_operator.select('employees_data', title='Sales Representative')
for emp in employees:
    print(emp)
print("2 ЗАПРОС. Изменить запись в таблице")
# Изменим заметку в таблице 'employees_data'
main_operator.update('employees_data', {'notes': 'Обновлено через ORM!'}, employee_id=1)

print("3 ЗАПРОС. Удалить запись в таблице")
# Удалим заказ
main_operator.delete('orders_data', customer_id='WOLZA')
# Удалим клиента
main_operator.delete('customers_data', customer_id='WOLZA')
