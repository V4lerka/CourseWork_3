from api_funcs import get_country_coordinates, get_aeroplanes
from db_funcs import TableCreator
from classes import DBManager


def main(countries: list, keyword: str) -> None:
    """Функция обновляет базу данных актуальными данными по самолетам в выбранных странах, удаляет при этом все старые
    данные и выводит некоторую статистику по самолетам в БД, ищет самолеты по ключевому слову"""

    geo_coordinates = get_country_coordinates(countries) #получаем координаты стран
    aeroplanes_by_countries = get_aeroplanes(geo_coordinates) #получаем инфо о самолетах выбранных стран
    with TableCreator() as tc:
         tc.clear_tables() #удаляем все старые данные из таблицы самолетов
         tc.fill_countries() #дополняем данные по странам
         tc.fill_aeroplanes(aeroplanes_by_countries) #заполняем новые данные по самолетам
    with DBManager() as dbm:
        stats = dbm.get_countries_and_aeroplanes_count() # получить кол-во самолетов по странам
        if stats:
            print("Количество самолетов по странам:")
            for k, v in stats.items():
                print(f"{k} - {v} шт.")
        else:
            print("Данные по самолетам отсутствуют в БД")
        all_jets = dbm.get_all_aeroplanes() # получить список всех судов
        if all_jets:
            print("==================================================================================================\n\
Список всех самолетов для выбранных стран:\n\
==================================================================================================")
            for jet in all_jets:
                print(jet)
        else:
            print("Данные по самолетам отсутствуют в БД")
        avg_speed = round(dbm.get_avg_speed(), 2) # вычислить среднюю скорость
        jets_hs = dbm.get_aeroplanes_with_higher_speed() # получить список самолетов со скоростью выше средней
        if jets_hs:
            print(f"==================================================================================================\n\
Список самолетов скорость которых выше средней ({avg_speed} м/с):\n\
==================================================================================================")
            for jet in jets_hs:
                print(jet)
        else:
            print(f"Данные по самолетам отсутствуют в БД")
        jets_kw = dbm.get_aeroplanes_with_keyword(keyword) # получить список самолетов по ключевым символам
        if jets_kw:
            print("==================================================================================================\n\
Список самолетов согласно паттерну в позывном:\n\
==================================================================================================")
            for jet in jets_kw:
                print(jet)
        else:
            print("По запросу ничего не найдено. Попробуйте изменить ключевое слово.")


if __name__ == "__main__":
    # Заполнить/актуализировать список стран и паттерн для поиска позывных самолетов в аргументах функции
    main(["Spain", "Germany", "Australia", "Argentina"], "LG")