import json
import os
from datetime import datetime, timezone
from json import JSONDecodeError

import psycopg2
from dotenv import load_dotenv

load_dotenv()


class TableCreator:
    """Класс для создания, заполнения, очистки и удаления таблиц в БД"""

    def __init__(self):
        self.connection = psycopg2.connect(
            host=f"{os.getenv("DATABASE_HOST")}",
            database=f"{os.getenv("DATABASE_NAME")}",
            user=f"{os.getenv("DATABASE_USER")}",
            password=f"{os.getenv("DATABASE_PASSWORD")}",
        )

    def create_tables(self) -> None:
        """Функция создает таблицы в БД"""

        try:
            with self.connection:
                with self.connection.cursor() as my_cur:
                    my_cur.execute("""CREATE TABLE IF NOT EXISTS countries
        (
            country_id serial,
            country_name varchar(255) PRIMARY KEY,
            latitude_min real,
            latitude_max real,
            longitude_min real,
            longitude_max real
        );""")
                    my_cur.execute("""CREATE TABLE IF NOT EXISTS aeroplanes
    (
        aeroplane_id varchar(255) PRIMARY KEY,
        callsign varchar(255),
        registered_in varchar(255),
        time_position timestamptz,
        last_contact timestamptz,
        longitude real,
        latitude real,
        baro_altitude real,
        on_ground bool,
        velocity real,
        true_track real,
        vertical_rate real,
        geo_altitude real,
        transponder_code varchar(255),
        country_space varchar(255),
        FOREIGN KEY (country_space) REFERENCES countries(country_name)
    );
    """)
        except psycopg2.Error as e:
            print(f"Ошибка при работе с БД: {e}")

    def drop_tables(self) -> None:
        """Функция удаляет таблицы"""

        try:
            with self.connection:
                with self.connection.cursor() as my_cur:
                    my_cur.execute("""DROP TABLE IF EXISTS countries CASCADE;
        DROP TABLE IF EXISTS aeroplanes;""")
        except psycopg2.Error as e:
            print(f"Ошибка при работе с БД: {e}")

    def clear_tables(self) -> None:
        """Функция удалает содержимое таблицы с самолетами"""

        try:
            with self.connection:
                with self.connection.cursor() as my_cur:
                    my_cur.execute("""TRUNCATE TABLE aeroplanes;""")
        except psycopg2.Error as e:
            print(f"Ошибка при работе с БД: {e}")

    def fill_countries(self) -> None:
        """Функция заполняет таблицу со странами в БД"""

        try:
            with open("countries.json") as f:
                data = json.load(f)
        except FileNotFoundError as e:
            print(f"Ошибка: {e}")
            data = {}
        except JSONDecodeError as e:
            print(f"Ошибка: {e}")
            data = {}
        if data:
            try:
                with self.connection:
                    with self.connection.cursor() as my_cur:
                        for country, coordinates in data.items():
                            my_cur.execute(
                                """INSERT INTO countries(country_name, latitude_min, latitude_max,
                                           longitude_min, longitude_max) VALUES(%s, %s, %s, %s, %s)
                                           ON CONFLICT (country_name) DO NOTHING""",
                                (country, *coordinates),
                            )
            except psycopg2.Error as e:
                print(f"Ошибка при работе с БД: {e}")

    def fill_aeroplanes(self, data: dict) -> None:
        """Функция заполняет таблицу с самолетами в БД"""
        try:
            with self.connection:
                with self.connection.cursor() as my_cur:
                    aeroplane_ids = []
                    for country, jets in data.items():
                        if jets and jets.get("states"):
                            for jet in jets["states"]:
                                if len(jet) >= 14 and jet[0] not in aeroplane_ids:
                                    if jet[3]:
                                        iso_str3 = datetime.fromtimestamp(
                                            jet[3], tz=timezone.utc
                                        ).isoformat()
                                    else:
                                        iso_str3 = None
                                    if jet[4]:
                                        iso_str4 = datetime.fromtimestamp(
                                            jet[4], tz=timezone.utc
                                        ).isoformat()
                                    else:
                                        iso_str4 = None
                                    my_cur.execute(
                                        """INSERT INTO aeroplanes(aeroplane_id, callsign, registered_in,
                                        time_position, last_contact, longitude, latitude, baro_altitude, on_ground,
                                        velocity, true_track, vertical_rate, geo_altitude, transponder_code,
                                        country_space) VALUES
                                        (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                                        RETURNING aeroplane_id""", (
                                            jet[0],
                                            jet[1],
                                            jet[2],
                                            iso_str3,
                                            iso_str4,
                                            jet[5],
                                            jet[6],
                                            jet[7],
                                            jet[8],
                                            jet[9],
                                            jet[10],
                                            jet[11],
                                            jet[13],
                                            jet[14],
                                            country,
                                        ),
                                    )
                                    aeroplane_id = my_cur.fetchone()[0]
                                    aeroplane_ids.append(aeroplane_id)
                                else:
                                    continue
                        else:
                            continue
        except psycopg2.Error as e:
            print(f"Ошибка при работе с БД: {e}")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.connection.close()
