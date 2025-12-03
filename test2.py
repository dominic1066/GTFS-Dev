import gtfs_kit as gk
# import argparse

import constants
import requests

import zipfile

# API Base URL
# API_BASE_URL = "https://edgy-nonluminescent-kymani.ngrok-free.dev/"
API_BASE_URL = "http://localhost:3000/"

path_for_static_data = "C:/GTFS"

def get_transit_cities():
    """
    Calls the /transit/GetTransitCities API endpoint.
    Returns a list of cities that have transit data.
    """
    url = f"{API_BASE_URL}/transit/GetTransitCities"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling GetTransitCities: {e}")
        return None


def download_gtfs(city: str,link: str, output_path: str) -> None:
    
    response = requests.get(link)
    if response.status_code == 200:
        with open(output_path, 'wb') as f:
            f.write(response.content)
            print(f"Downloaded GTFS data for {city} to {output_path}")
    # gk.download_gtfs(link, output_path)

# def load_gtfs(file_path: str) -> gk.GTFS:
#     gtfs_data = gk.read_gtfs(file_path)
#     print(f"Loaded GTFS data from {file_path}")
#     return gtfs_data

def get_routes_to_monitor():
    """
    Calls the /transit/GetRoutesToMonitor API endpoint.
    Returns a list of transit routes that are being monitored.
    """
    url = f"{API_BASE_URL}/transit/GetRoutesToMonitor"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling GetRoutesToMonitor: {e}")
        return None


def main():

    transit_cities = get_transit_cities()
    if transit_cities:
        print("Transit Cities:", len(transit_cities['cities']))
    else:
        print("Failed to retrieve transit cities.")
        return

    route_to_monitor = get_routes_to_monitor()
    if route_to_monitor:
        print("Routes to Monitor:", len(route_to_monitor['routes']))
    else:
        print("Failed to retrieve routes to monitor.")
        return
    
    for city in transit_cities['cities']:
        print(f" - {city['CityName']} (link: {city['GTFSStaticLink']})")
        city_id = city['Id']

        download_gtfs(city['CityName'], city['GTFSStaticLink'], f"{path_for_static_data}/{city['CityName']}.zip")

        try:
            with zipfile.ZipFile(f"{path_for_static_data}/{city['CityName']}.zip", 'r') as zip_ref:
                zip_ref.extractall(f"{path_for_static_data}/{city['CityName']}")
            print(f"Extracted GTFS data for {city['CityName']}")
        except zipfile.BadZipFile as e:
            print(f"Error extracting GTFS data for {city['CityName']}: {e}")
            continue
        except FileNotFoundError as e:
            print(f"GTFS zip file not found for {city['CityName']}: {e}")
            continue


            


if __name__ == "__main__":
    main()