from api_funcs import get_country_coordinates, get_aeroplanes
from db_funcs import drop_tables, create_tables, fill_countries, fill_aeroplanes, clear_tables
import os

import psycopg2
from dotenv import load_dotenv


def main(countries: list) -> None:
    """Функция обновляет базу данных актуальными данными по самолетам в выбранных странах"""

    load_dotenv()
    # подключение
    connection1 = psycopg2.connect(
        host=f"{os.getenv("DATABASE_HOST")}",
        database=f"{os.getenv("DATABASE_NAME")}",
        user=f"{os.getenv("DATABASE_USER")}",
        password=f"{os.getenv("DATABASE_PASSWORD")}"
    )
    geo_coordinates = get_country_coordinates(countries) #получаем координаты стран
    aeroplanes_by_countries = get_aeroplanes(geo_coordinates) #получаем инфо о самолетах выбранных стран
    # drop_tables(connection1)
    # create_tables(connection1)
    # clear_tables(connection1) #удаляем все старые данные из таблицы стран и самолетов
    fill_countries(connection1) #заполняем данные по странам
    fill_aeroplanes(connection1, aeroplanes_by_countries)
    # print(geo_coordinates)
    connection1.close()


if __name__ == "__main__":
    #Заполнить/актуализировать список стран в аргументе функции
    main(["Russia"])