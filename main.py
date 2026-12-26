from api_funcs import get_country_coordinates, get_aeroplanes

def main():
    geo_coordinates = get_country_coordinates(["Canada", "Spain"])
    aeroplanes_by_countries = get_aeroplanes(geo_coordinates)
    print(aeroplanes_by_countries)

if __name__ == "__main__":
    main()