import csv


class CSVReader:
    """
    Класс для чтения и извлечения CSV файлов.
    Преобразует данные из CSV формата в список словарей Python,
    где ключами являются заголовки столбцов файла.
    """

    @staticmethod
    def read_csv(filename, delimiter=',', encoding='utf-8'):
        """
        Читает CSV файл и возвращает список словарей.
        Args:
            filename: Путь к CSV файлу.
            delimiter: Разделитель полей в файле (по умолчанию запятая).
            encoding: Кодировка файла.
        Returns:
            list[dict]: Список строк файла, где каждая строка — словарь
        """
        try:
            with open(filename, 'r', encoding=encoding) as file:
                # DictReader автоматически использует первую строку как ключи
                reader = csv.DictReader(file, delimiter=delimiter)
                data = [dict(row) for row in reader]

            print(f"Успешно прочитано {len(data)} записей из '{filename}'")
            return data

        except FileNotFoundError:
            print(f"Ошибка: Файл '{filename}' не найден!")
            raise
        except Exception as e:
            print(f"Ошибка при чтении файла '{filename}': {e}")
            raise