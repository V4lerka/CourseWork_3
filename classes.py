import os
from typing import Any

import psycopg2
from dotenv import load_dotenv

load_dotenv()


class DBManager:
    """Класс для работы с данными в БД"""

    def __init__(self):
        self.connection = psycopg2.connect(
            host=f"{os.getenv("DATABASE_HOST")}",
            database=f"{os.getenv("DATABASE_NAME")}",
            user=f"{os.getenv("DATABASE_USER")}",
            password=f"{os.getenv("DATABASE_PASSWORD")}",
        )

    def get_countries_and_aeroplanes_count(self) -> dict[str, int]:
        """Получает список всех стран и количество самолетов в их воздушных пространствах в виде словаря"""
        try:
            with self.connection:
                with self.connection.cursor() as my_cur:
                    my_cur.execute("""SELECT countries.country_name, count(*)
                                    FROM countries
                                    JOIN aeroplanes ON countries.country_name = aeroplanes.country_space
                                    GROUP BY countries.country_name;""")
                    rows = my_cur.fetchall()
        except psycopg2.Error as e:
            print(f"Ошибка при работе с БД: {e}")
            return {}
        else:
            jets = {}
            if rows:
                for row in rows:
                    jets[row[0]] = row[1]
                return jets
            else:
                return jets

    def get_all_aeroplanes(self) -> list[dict[str, Any]]:
        """Получает список всех воздушных судов"""
        try:
            with self.connection:
                with self.connection.cursor() as my_cur:
                    my_cur.execute("""SELECT * FROM aeroplanes;""")
                    rows = my_cur.fetchall()
        except psycopg2.Error as e:
            print(f"Ошибка при работе с БД: {e}")
            return []
        else:
            keys = (
                "aeroplane_id",
                "callsign",
                "registered_in",
                "time_position",
                "last_contact",
                "longitude",
                "latitude",
                "baro_altitude",
                "on_ground",
                "velocity",
                "true_track",
                "vertical_rate",
                "geo_altitude",
                "transponder_code",
                "country_space",
            )
            jets = [dict(zip(keys, row)) for row in rows if rows]
            return jets

    def get_avg_speed(self) -> float:
        """Получает среднюю скорость по самолетам"""
        try:
            with self.connection:
                with self.connection.cursor() as my_cur:
                    my_cur.execute("""SELECT AVG(velocity) FROM aeroplanes;""")
                    speed = my_cur.fetchone()
        except psycopg2.Error as e:
            print(f"Ошибка при работе с БД: {e}")
            return 0.0
        else:
            if speed:
                return speed[0]
            else:
                print("Данные по самолетам отсутствуют")
                return 0.0

    def get_aeroplanes_with_higher_speed(self) -> list[dict[str, Any]]:
        """Получает список всех самолетов, у которых скорость выше средней"""
        try:
            with self.connection:
                with self.connection.cursor() as my_cur:
                    my_cur.execute("""SELECT * FROM aeroplanes WHERE aeroplanes.velocity > (SELECT AVG(velocity)
                    FROM aeroplanes);""")
                    rows = my_cur.fetchall()
        except psycopg2.Error as e:
            print(f"Ошибка при работе с БД: {e}")
            return []
        else:
            keys = (
                "aeroplane_id",
                "callsign",
                "registered_in",
                "time_position",
                "last_contact",
                "longitude",
                "latitude",
                "baro_altitude",
                "on_ground",
                "velocity",
                "true_track",
                "vertical_rate",
                "geo_altitude",
                "transponder_code",
                "country_space",
            )
            jets = [dict(zip(keys, row)) for row in rows if rows]
            return jets

    def get_aeroplanes_with_keyword(self, symbols: str) -> list[dict[str, Any]]:
        """Получает список всех самолетов, в позывном которых содержатся переданные в метод символы"""
        pattern = f"%{symbols}%"
        try:
            with self.connection:
                with self.connection.cursor() as my_cur:
                    my_cur.execute(
                        """SELECT * FROM aeroplanes
                    WHERE aeroplanes.callsign ILIKE %s""",
                        (pattern,),
                    )
                    rows = my_cur.fetchall()
        except psycopg2.Error as e:
            print(f"Ошибка при работе с БД: {e}")
            return []
        else:
            keys = (
                "aeroplane_id",
                "callsign",
                "registered_in",
                "time_position",
                "last_contact",
                "longitude",
                "latitude",
                "baro_altitude",
                "on_ground",
                "velocity",
                "true_track",
                "vertical_rate",
                "geo_altitude",
                "transponder_code",
                "country_space",
            )
            jets = [dict(zip(keys, row)) for row in rows if rows]
            return jets

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.connection.close()
