import json
import time

import requests


def decorator_data_saver(filename="countries.json"):
    """Декоратор пополняет файл с данными о странах в ходе запроса к API, чтобы повторные запросы к API проходили
    быстрее (если страна уже есть в файле, координаты берутся из файла, а не с сервера
    """

    def wrapper(func):
        def inner(*args, **kwargs):
            result = func(*args, **kwargs)
            with open(filename, "r") as file:
                cache = json.load(file)
            for country in result.keys():
                if result.get(country) and country not in cache.keys():
                    cache[country] = result.get(country)
                else:
                    continue
            with open(filename, "w") as file:
                json.dump(cache, file, indent=4)
            return result

        return inner

    return wrapper


@decorator_data_saver()
def get_country_coordinates(
    countries: list, filename="countries.json"
) -> dict[str, list | None]:
    """Функция для отправки запроса к API и получения координат стран"""

    url = "https://nominatim.openstreetmap.org/search"
    headers = {"User-Agent": "test-app/1.0"}
    coordinates_for_countries = {}
    with open(filename, "r") as file:
        cache = json.load(file)
    for country in countries:
        params_nominatim = {"country": country, "format": "json", "limit": 1}
        if country in cache.keys():
            coordinates_for_countries[country] = cache.get(country)
        else:
            try:
                response = requests.get(
                    url=url, params=params_nominatim, headers=headers, timeout=3
                )
                response.raise_for_status()
                data = response.json()
            except requests.TooManyRedirects as e:
                print(f"Слишком много перенаправлений: {e}")
                coordinates_for_countries[country] = None
            except requests.Timeout as e:
                print(f"Превышено время ожидания: {e}")
                coordinates_for_countries[country] = None
            except requests.HTTPError as e:
                print(f"HTTP ошибка: {e}")
                coordinates_for_countries[country] = None
            except requests.ConnectionError as e:
                print(f"Ошибка соединения: {e}")
                coordinates_for_countries[country] = None
            except requests.JSONDecodeError as e:
                print(f"Не удалось преобразовать ответ сервера в json: {e}")
                coordinates_for_countries[country] = None
            except requests.RequestException as e:
                print(f"Непредвиденная ошибка запроса: {e}")
                coordinates_for_countries[country] = None
            else:
                if data:
                    if data[0].get("boundingbox"):
                        coordinates_for_countries[country] = data[0]["boundingbox"]
                    else:
                        coordinates_for_countries[country] = None
                else:
                    coordinates_for_countries[country] = None
            finally:
                time.sleep(1.1)
    return coordinates_for_countries


def get_aeroplanes(geo_coordinates: dict) -> dict[str, dict | None]:
    """Функция для отправки запроса к API и получения информации по самолетам в пределах выбранных стран"""

    aeroplanes = {}
    if geo_coordinates:
        for country, coordinates in geo_coordinates.items():
            url = "https://opensky-network.org/api/states/all?"
            if coordinates and len(coordinates) == 4:
                params = {
                    "lamin": coordinates[0],
                    "lamax": coordinates[1],
                    "lomin": coordinates[2],
                    "lomax": coordinates[3],
                }
            else:
                params = {}
            try:
                response = requests.get(url=url, params=params, timeout=3)
                response.raise_for_status()
                data = response.json()
            except requests.TooManyRedirects as e:
                print(f"Слишком много перенаправлений: {e}")
                aeroplanes[country] = None
            except requests.Timeout as e:
                print(f"Превышено время ожидания: {e}")
                aeroplanes[country] = None
            except requests.HTTPError as e:
                print(f"HTTP ошибка: {e}")
                aeroplanes[country] = None
            except requests.ConnectionError as e:
                print(f"Ошибка соединения: {e}")
                aeroplanes[country] = None
            except requests.JSONDecodeError as e:
                print(f"Ошибка декодирования json: {e}")
                aeroplanes[country] = None
            except requests.RequestException as e:
                print(f"Непредвиденная ошибка запроса: {e}")
                aeroplanes[country] = None
            else:
                aeroplanes[country] = data
            finally:
                time.sleep(1.1)
        return aeroplanes
    else:
        print("Данные по координатам стран не были переданы")
        return aeroplanes
