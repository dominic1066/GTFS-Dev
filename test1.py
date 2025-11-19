import gtfs_kit as gk
import argparse

import constants
import requests

# API Base URL
# API_BASE_URL = "https://edgy-nonluminescent-kymani.ngrok-free.dev/"
API_BASE_URL = "http://localhost:3000/"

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

def submit_route(route_id: str, city_id: int, short_name: str, route_type: int, 
                 long_name: str = None, agency_id: str = None):
    """
    Calls the /transit/SubmitRoute API endpoint.
    Submits a new transit route with validation.
    
    Args:
        route_id (str): Unique identifier for the route (required)
        city_id (int): ID of the city this route belongs to (required)
        short_name (str): Short name/code for the route (required)
        route_type (int): Type of transit route (required, 0-7, 11-12)
        long_name (str): Long descriptive name for the route (optional)
        agency_id (str): ID of the transit agency (optional)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/transit/SubmitRoute"
    
    payload = {
        "routeId": route_id,
        "cityId": city_id,
        "shortName": short_name,
        "routeType": route_type
    }
    
    if long_name:
        payload["longName"] = long_name
    if agency_id:
        payload["agencyId"] = agency_id
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitRoute: {e}")
        if hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def download_gtfs(city: str, output_path: str) -> None:
    url = constants.paths.get(city)
    if not url:
        raise ValueError(f"GTFS URL for city '{city}' not found.")
    
    gk.download_gtfs(url, output_path)
    print(f"Downloaded GTFS data for {city} to {output_path}")

# def load_gtfs(file_path: str) -> gk.GTFS:
#     gtfs_data = gk.read_gtfs(file_path)
#     print(f"Loaded GTFS data from {file_path}")
#     return gtfs_data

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

        # parser = argparse.ArgumentParser(description="Download GTFS data for a specified city.")
        # parser.add_argument("city", type=str, help="Name of the city to download GTFS data for.")
        
        # args = parser.parse_args()
        # local_filename = load_city(args.city)
        # feed = gk.read_feed(constants.paths[args.city.upper()], dist_units="km")
        feed = gk.read_feed(city['GTFSStaticLink'], dist_units="km")
        description = feed.describe()
        print(description)
        # routes = feed.get_routes()
        # print(routes)
        # for route_id in routes['route_id']:
        #     # trips = feed.get_trips_by_route(route_id)
        #     print(f"Route ID: {route_id}")
        #     # print(trips)

        # 2. Iterate through each row in the 'routes' DataFrame
        print("Iterating through routes using iterrows():")
        for index, route in feed.routes.iterrows():
            # 'route' is a Pandas Series
            route_id = route['route_id']
            short_name = route['route_short_name']
            long_name = route['route_long_name']
            agency_id = route['agency_id']
            route_type = route['route_type']
            print(f"  Route ID: {route_id}, Short Name: {short_name}, Long Name: {long_name}, Agency ID: {agency_id}, Route Type: {route_type}")

            # submit_route(
            #     route_id=route_id,
            #     city_id=city_id, 
            #     short_name=short_name,
            #     route_type=route_type,
            #     long_name=long_name,
            #     agency_id=agency_id
            # )


if __name__ == "__main__":
    main()