import gtfs_kit as gk
import pandas
# import argparse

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

# Legacy transit endpoints (deprecated - use GTFS endpoints instead)
def submit_route(route_id: str, city_id: int, short_name: str, route_type: int, 
                 long_name: str = None, agency_id: str = None):
    """
    DEPRECATED: Use GTFS endpoints instead.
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

# def submit_calendar(service_id: str, city_id: int, monday: bool, tuesday: bool, 
#                     wednesday: bool, thursday: bool, friday: bool, saturday: bool, 
#                     sunday: bool, start_date: str, end_date: str):
#     """
#     DEPRECATED: Use submit_gtfs_calendar_date instead.
#     Calls the /transit/SubmitCalendar API endpoint.
#     Submits a new service calendar.
    
#     Args:
#         service_id (str): Unique identifier for the service calendar (required)
#         city_id (int): ID of the city this calendar belongs to (required)
#         monday (bool): Service operates on Mondays
#         tuesday (bool): Service operates on Tuesdays
#         wednesday (bool): Service operates on Wednesdays
#         thursday (bool): Service operates on Thursdays
#         friday (bool): Service operates on Fridays
#         saturday (bool): Service operates on Saturdays
#         sunday (bool): Service operates on Sundays
#         start_date (str): Start date of service (YYYY-MM-DD)
#         end_date (str): End date of service (YYYY-MM-DD)
    
#     Returns:
#         dict: API response or None on error
#     """
#     url = f"{API_BASE_URL}/transit/SubmitCalendar"
    
#     # Format dates from YYYYMMDD to YYYY-MM-DD for SQL Server
#     formatted_start_date = f"{start_date[:4]}-{start_date[4:6]}-{start_date[6:]}"
#     formatted_end_date = f"{end_date[:4]}-{end_date[4:6]}-{end_date[6:]}"
    
#     payload = {
#         "serviceId": service_id,
#         "cityId": city_id,
#         "monday": monday,
#         "tuesday": tuesday,
#         "wednesday": wednesday,
#         "thursday": thursday,
#         "friday": friday,
#         "saturday": saturday,
#         "sunday": sunday,
#         "startDate": formatted_start_date,
#         "endDate": formatted_end_date
#     }
    
#     try:
#         response = requests.post(url, json=payload)
#         response.raise_for_status()
#         return response.json()
#     except requests.exceptions.RequestException as e:
#         print(f"Error calling SubmitCalendar: {e}")
#         if hasattr(e.response, 'text'):
#             print(f"Response: {e.response.text}")
#         return None

# GTFS API Endpoints
def submit_gtfs_route(city_id: int, route_id: str, route_short_name: str, route_long_name: str,
                      route_type: int, agency_id: str = None, route_desc: str = None,
                      route_url: str = None, route_color: str = None, route_text_color: str = None,
                      route_sort_order: int = None):
    """
    Calls the /gtfs/SubmitRoute API endpoint.
    Creates or updates a transit route.
    
    Args:
        city_id (int): ID of the city this route belongs to (required)
        route_id (str): Unique identifier for the route (required)
        route_short_name (str): Short name of the route (required)
        route_long_name (str): Full name of the route (required)
        route_type (int): Type of transportation (0-12) (required)
        agency_id (str): Agency operating the route (optional)
        route_desc (str): Description of the route (optional)
        route_url (str): URL of a web page about the route (optional)
        route_color (str): Route color in hex (without #) (optional)
        route_text_color (str): Legible text color in hex (optional)
        route_sort_order (int): Order for route presentation (optional)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/gtfs/SubmitRoute"
    
    payload = {
        "cityId": city_id,
        "routeId": route_id,
        "routeShortName": route_short_name,
        "routeLongName": route_long_name,
        "routeType": int(route_type)
    }
    
    if agency_id:
        payload["agencyId"] = agency_id
    if route_desc:
        payload["routeDesc"] = route_desc
    if route_url:
        payload["routeUrl"] = route_url
    if route_color:
        payload["routeColor"] = route_color
    if route_text_color:
        payload["routeTextColor"] = route_text_color
    if route_sort_order is not None:
        payload["routeSortOrder"] = route_sort_order
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitRoute: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def submit_gtfs_agency(city_id: int, agency_id: str, agency_name: str, agency_url: str, agency_timezone: str,
                       agency_lang: str = None, agency_phone: str = None, 
                       agency_fare_url: str = None, agency_email: str = None):
    """
    Calls the /gtfs/SubmitAgency API endpoint.
    Creates or updates a transit agency.
    
    Args:
        city_id (int): ID of the city this agency belongs to (required)
        agency_id (str): Unique identifier for the agency (required)
        agency_name (str): Full name of the transit agency (required)
        agency_url (str): URL of the transit agency (required)
        agency_timezone (str): Timezone where the agency is located (required)
        agency_lang (str): Primary language used by this agency (optional)
        agency_phone (str): Phone number for the agency (optional)
        agency_fare_url (str): URL for purchasing tickets (optional)
        agency_email (str): Email address for the agency (optional)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/gtfs/SubmitAgency"
    
    payload = {
        "cityId": city_id,
        "agencyId": agency_id,
        "agencyName": agency_name,
        "agencyUrl": agency_url,
        "agencyTimezone": agency_timezone
    }
    
    if agency_lang:
        payload["agencyLang"] = agency_lang
    if agency_phone:
        payload["agencyPhone"] = agency_phone
    if agency_fare_url:
        payload["agencyFareUrl"] = agency_fare_url
    if agency_email:
        payload["agencyEmail"] = agency_email
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitAgency: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def submit_gtfs_stop(city_id: int, stop_id: str, stop_name: str, stop_lat: float, stop_lon: float,
                     stop_code: str = None, stop_desc: str = None, zone_id: str = None,
                     stop_url: str = None, location_type: int = None, parent_station: str = None,
                     stop_timezone: str = None, wheelchair_boarding: int = None):
    """
    Calls the /gtfs/SubmitStop API endpoint.
    Creates or updates a transit stop.
    
    Args:
        city_id (int): ID of the city this stop belongs to (required)
        stop_id (str): Unique identifier for the stop (required)
        stop_name (str): Name of the stop (required)
        stop_lat (float): Latitude of the stop (required)
        stop_lon (float): Longitude of the stop (required)
        stop_code (str): Short text or number identifying the stop (optional)
        stop_desc (str): Description of the stop (optional)
        zone_id (str): Fare zone for the stop (optional)
        stop_url (str): URL about the stop (optional)
        location_type (int): Type of location (0-4) (optional)
        parent_station (str): Parent station stop_id (optional)
        stop_timezone (str): Timezone of the stop (optional)
        wheelchair_boarding (int): Wheelchair accessibility (0-2) (optional)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/gtfs/SubmitStop"
    
    payload = {
        "cityId": city_id,
        "stopId": stop_id,
        "stopName": stop_name,
        "stopLat": stop_lat,
        "stopLon": stop_lon
    }
    
    if stop_code is not None:
        payload["stopCode"] = stop_code
    if not pandas.isna(stop_desc):
        payload["stopDesc"] = stop_desc
    if not pandas.isna(zone_id):
        payload["zoneId"] = zone_id
    if not pandas.isna(stop_url):
        payload["stopUrl"] = stop_url
    if location_type is not None:
        payload["locationType"] = int(location_type)
    if not pandas.isna(parent_station):
        payload["parentStation"] = parent_station
    if not pandas.isna(stop_timezone):
        payload["stopTimezone"] = stop_timezone
    if wheelchair_boarding is not None:
        payload["wheelchairBoarding"] = wheelchair_boarding
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitStop: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def submit_gtfs_trip(city_id: int, route_id: str, service_id: str, trip_id: str,
                     trip_headsign: str = None, trip_short_name: str = None,
                     direction_id: int = None, block_id: str = None,
                     shape_id: str = None, wheelchair_accessible: int = None,
                     bikes_allowed: int = None):
    """
    Calls the /gtfs/SubmitTrip API endpoint.
    Creates or updates a transit trip.
    
    Args:
        city_id (int): ID of the city this trip belongs to (required)
        route_id (str): Route ID this trip belongs to (required)
        service_id (str): Service ID indicating days trip runs (required)
        trip_id (str): Unique identifier for the trip (required)
        trip_headsign (str): Destination signage text (optional)
        trip_short_name (str): Public facing trip identifier (optional)
        direction_id (int): Direction of travel (0 or 1) (optional)
        block_id (str): Block ID for the trip (optional)
        shape_id (str): Shape ID defining vehicle path (optional)
        wheelchair_accessible (int): Wheelchair accessibility (0-2) (optional)
        bikes_allowed (int): Bikes allowed (0-2) (optional)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/gtfs/SubmitTrip"
    
    payload = {
        "cityId": city_id,
        "routeId": route_id,
        "serviceId": service_id,
        "tripId": trip_id
    }
    
    if not pandas.isna(trip_headsign):
        payload["tripHeadsign"] = trip_headsign
    if not pandas.isna(trip_short_name):
        payload["tripShortName"] = trip_short_name
    if direction_id is not None:
        payload["directionId"] = direction_id
    if not pandas.isna(block_id):
        payload["blockId"] = block_id
    if shape_id:
        payload["shapeId"] = shape_id
    if not pandas.isna(wheelchair_accessible) and wheelchair_accessible is not None:
        payload["wheelchairAccessible"] = int(wheelchair_accessible)
    if bikes_allowed is not None:
        payload["bikesAllowed"] = bikes_allowed
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitTrip: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def submit_gtfs_stop_time(city_id: int, trip_id: str, arrival_time: str, departure_time: str,
                          stop_id: str, stop_sequence: int,
                          stop_headsign: str = None, pickup_type: int = None,
                          drop_off_type: int = None, shape_dist_traveled: float = None,
                          timepoint: int = None):
    """
    Calls the /gtfs/SubmitStopTime API endpoint.
    Creates or updates a stop time for a trip.
    
    Args:
        city_id (int): ID of the city this stop time belongs to (required)
        trip_id (str): Trip ID this stop time belongs to (required)
        arrival_time (str): Arrival time at the stop (HH:MM:SS) (required)
        departure_time (str): Departure time from the stop (HH:MM:SS) (required)
        stop_id (str): Stop ID where vehicle stops (required)
        stop_sequence (int): Order of stops for trip (required)
        stop_headsign (str): Signage text at this stop (optional)
        pickup_type (int): Pickup method (0-3) (optional)
        drop_off_type (int): Drop off method (0-3) (optional)
        shape_dist_traveled (float): Distance from first shape point (optional)
        timepoint (int): Whether times are exact (0-1) (optional)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/gtfs/SubmitStopTime"
    
    payload = {
        "cityId": city_id,
        "tripId": trip_id,
        "arrivalTime": arrival_time,
        "departureTime": departure_time,
        "stopId": stop_id,
        "stopSequence": int(stop_sequence)
    }
    
    if not pandas.isna(stop_headsign):
        payload["stopHeadsign"] = stop_headsign
    if pickup_type is not None:
        payload["pickupType"] = int(pickup_type)
    if drop_off_type is not None:
        payload["dropOffType"] = int(drop_off_type)
    if not pandas.isna(shape_dist_traveled) and shape_dist_traveled is not None:
        payload["shapeDistTraveled"] = shape_dist_traveled
    if timepoint is not None:
        payload["timepoint"] = int(timepoint)
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitStopTime: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
            print(f"Payload: {payload}")
        return None

def submit_gtfs_shape(city_id: int, shape_id: str, shape_pt_lat: float, shape_pt_lon: float,
                      shape_pt_sequence: int, shape_dist_traveled: float = None):
    """
    Calls the /gtfs/SubmitShape API endpoint.
    Creates or updates a shape point for a route.
    
    Args:
        city_id (int): ID of the city this shape belongs to (required)
        shape_id (str): Unique identifier for the shape (required)
        shape_pt_lat (float): Latitude of shape point (required)
        shape_pt_lon (float): Longitude of shape point (required)
        shape_pt_sequence (int): Sequence order of the shape point (required)
        shape_dist_traveled (float): Distance from first point (optional)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/gtfs/SubmitShape"
    
    payload = {
        "cityId": city_id,
        "shapeId": shape_id,
        "shapePtLat": shape_pt_lat,
        "shapePtLon": shape_pt_lon,
        "shapePtSequence": shape_pt_sequence
    }
    
    if shape_dist_traveled is not None:
        payload["shapeDistTraveled"] = shape_dist_traveled
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitShape: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def submit_gtfs_calendar_date(city_id: int, service_id: str, date: str, exception_type: int):
    """
    Calls the /gtfs/SubmitCalendarDate API endpoint.
    Creates or updates calendar exceptions (dates when service differs from normal).
    
    Args:
        city_id (int): ID of the city this calendar date belongs to (required)
        service_id (str): Service ID to which exception applies (required)
        date (str): Date when service exception occurs (YYYY-MM-DD) (required)
        exception_type (int): Type of exception (1=added, 2=removed) (required)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/gtfs/SubmitCalendarDate"
    formatted_date = f"{date[:4]}-{date[4:6]}-{date[6:]}"
    
    payload = {
        "cityId": city_id,
        "serviceId": service_id,
        "date": formatted_date,
        "exceptionType": exception_type
    }
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitCalendarDate: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def submit_gtfs_calendar(city_id: int, service_id: str, monday: int, tuesday: int,
                         wednesday: int, thursday: int, friday: int, saturday: int,
                         sunday: int, start_date: str, end_date: str):
    """
    Calls the /gtfs/SubmitCalendar API endpoint.
    Creates or updates a service calendar defining regular weekly schedules.
    
    Args:
        city_id (int): ID of the city this calendar belongs to (required)
        service_id (str): Unique identifier for the service (required)
        monday (int): Service operates on Mondays (1=yes, 0=no) (required)
        tuesday (int): Service operates on Tuesdays (1=yes, 0=no) (required)
        wednesday (int): Service operates on Wednesdays (1=yes, 0=no) (required)
        thursday (int): Service operates on Thursdays (1=yes, 0=no) (required)
        friday (int): Service operates on Fridays (1=yes, 0=no) (required)
        saturday (int): Service operates on Saturdays (1=yes, 0=no) (required)
        sunday (int): Service operates on Sundays (1=yes, 0=no) (required)
        start_date (str): Start date of service (YYYY-MM-DD or YYYYMMDD) (required)
        end_date (str): End date of service (YYYY-MM-DD or YYYYMMDD) (required)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/gtfs/SubmitCalendar"
    
    # Format dates if they're in YYYYMMDD format
    if len(start_date) == 8 and '-' not in start_date:
        start_date = f"{start_date[:4]}-{start_date[4:6]}-{start_date[6:]}"
    if len(end_date) == 8 and '-' not in end_date:
        end_date = f"{end_date[:4]}-{end_date[4:6]}-{end_date[6:]}"
    
    payload = {
        "cityId": city_id,
        "serviceId": service_id,
        "monday": monday,
        "tuesday": tuesday,
        "wednesday": wednesday,
        "thursday": thursday,
        "friday": friday,
        "saturday": saturday,
        "sunday": sunday,
        "startDate": start_date,
        "endDate": end_date
    }
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitCalendar: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def submit_gtfs_fare_attribute(city_id: int, fare_id: str, price: float, currency_type: str,
                               payment_method: int, transfers: int = None,
                               agency_id: str = None, transfer_duration: int = None):
    """
    Calls the /gtfs/SubmitFareAttribute API endpoint.
    Creates or updates fare information.
    
    Args:
        city_id (int): ID of the city this fare belongs to (required)
        fare_id (str): Unique identifier for the fare (required)
        price (float): Fare price (required)
        currency_type (str): ISO 4217 currency code (required)
        payment_method (int): When payment is made (0=on board, 1=before) (required)
        transfers (int): Number of transfers permitted (0-2, null=unlimited) (optional)
        agency_id (str): Agency ID for the fare (optional)
        transfer_duration (int): Transfer expiration time in seconds (optional)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/gtfs/SubmitFareAttribute"
    
    payload = {
        "cityId": city_id,
        "fareId": fare_id,
        "price": price,
        "currencyType": currency_type,
        "paymentMethod": payment_method
    }
    
    if transfers is not None:
        payload["transfers"] = transfers
    if agency_id:
        payload["agencyId"] = agency_id
    if transfer_duration is not None:
        payload["transferDuration"] = transfer_duration
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitFareAttribute: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def submit_gtfs_fare_rule(city_id: int, fare_id: str, route_id: str = None, origin_id: str = None,
                          destination_id: str = None, contains_id: str = None):
    """
    Calls the /gtfs/SubmitFareRule API endpoint.
    Creates or updates fare rules (how fares apply to routes/zones).
    
    Args:
        city_id (int): ID of the city this fare rule belongs to (required)
        fare_id (str): Fare ID that applies to this rule (required)
        route_id (str): Route ID the fare applies to (optional)
        origin_id (str): Origin zone ID (optional)
        destination_id (str): Destination zone ID (optional)
        contains_id (str): Zone ID in itinerary (optional)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/gtfs/SubmitFareRule"
    
    payload = {
        "cityId": city_id,
        "fareId": fare_id
    }
    
    if route_id:
        payload["routeId"] = route_id
    if origin_id:
        payload["originId"] = origin_id
    if destination_id:
        payload["destinationId"] = destination_id
    if contains_id:
        payload["containsId"] = contains_id
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitFareRule: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def submit_gtfs_feed_info(city_id: int, feed_publisher_name: str, feed_publisher_url: str, feed_lang: str,
                          default_lang: str = None, feed_start_date: str = None,
                          feed_end_date: str = None, feed_version: str = None,
                          feed_contact_email: str = None, feed_contact_url: str = None):
    """
    Calls the /gtfs/SubmitFeedInfo API endpoint.
    Creates or updates feed metadata information.
    
    Args:
        city_id (int): ID of the city this feed info belongs to (required)
        feed_publisher_name (str): Name of organization publishing the feed (required)
        feed_publisher_url (str): URL of the publisher's website (required)
        feed_lang (str): Default language for text in feed (required)
        default_lang (str): Language when consumer doesn't know rider's language (optional)
        feed_start_date (str): Feed validity start date (YYYY-MM-DD) (optional)
        feed_end_date (str): Feed validity end date (YYYY-MM-DD) (optional)
        feed_version (str): Version string for the feed (optional)
        feed_contact_email (str): Email for feed communication (optional)
        feed_contact_url (str): URL for contact information (optional)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/gtfs/SubmitFeedInfo"
    
    payload = {
        "cityId": city_id,
        "feedPublisherName": feed_publisher_name,
        "feedPublisherUrl": feed_publisher_url,
        "feedLang": feed_lang
    }
    
    if default_lang:
        payload["defaultLang"] = default_lang
    if feed_start_date:
        payload["feedStartDate"] = feed_start_date
    if feed_end_date:
        payload["feedEndDate"] = feed_end_date
    if feed_version:
        payload["feedVersion"] = feed_version
    if feed_contact_email:
        payload["feedContactEmail"] = feed_contact_email
    if feed_contact_url:
        payload["feedContactUrl"] = feed_contact_url
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitFeedInfo: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def submit_gtfs_frequency(city_id: int, trip_id: str, start_time: str, end_time: str,
                          headway_secs: int, exact_times: int = None):
    """
    Calls the /gtfs/SubmitFrequency API endpoint.
    Creates or updates headway-based service (frequency of service).
    
    Args:
        city_id (int): ID of the city this frequency belongs to (required)
        trip_id (str): Trip ID this frequency applies to (required)
        start_time (str): Headway service begins (HH:MM:SS) (required)
        end_time (str): Headway service ends (HH:MM:SS) (required)
        headway_secs (int): Time in seconds between departures (required)
        exact_times (int): Type of service (0=not scheduled, 1=scheduled) (optional)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/gtfs/SubmitFrequency"
    
    payload = {
        "cityId": city_id,
        "tripId": trip_id,
        "startTime": start_time,
        "endTime": end_time,
        "headwaySecs": headway_secs
    }
    
    if exact_times is not None:
        payload["exactTimes"] = exact_times
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitFrequency: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def submit_gtfs_pathway(city_id: int, pathway_id: str, from_stop_id: str, to_stop_id: str,
                        pathway_mode: int, is_bidirectional: int,
                        length: float = None, traversal_time: int = None,
                        stair_count: int = None, max_slope: float = None,
                        min_width: float = None, signposted_as: str = None,
                        reversed_signposted_as: str = None):
    """
    Calls the /gtfs/SubmitPathway API endpoint.
    Creates or updates pathways linking locations within stations.
    
    Args:
        city_id (int): ID of the city this pathway belongs to (required)
        pathway_id (str): Unique identifier for the pathway (required)
        from_stop_id (str): Stop ID where pathway begins (required)
        to_stop_id (str): Stop ID where pathway ends (required)
        pathway_mode (int): Type of pathway (1-7) (required)
        is_bidirectional (int): Bidirectional usage (0-1) (required)
        length (float): Horizontal length in meters (optional)
        traversal_time (int): Average walk time in seconds (optional)
        stair_count (int): Number of stairs (optional)
        max_slope (float): Maximum slope ratio (optional)
        min_width (float): Minimum width in meters (optional)
        signposted_as (str): Text from signage (optional)
        reversed_signposted_as (str): Text in reverse direction (optional)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/gtfs/SubmitPathway"
    
    payload = {
        "cityId": city_id,
        "pathwayId": pathway_id,
        "fromStopId": from_stop_id,
        "toStopId": to_stop_id,
        "pathwayMode": pathway_mode,
        "isBidirectional": is_bidirectional
    }
    
    if length is not None:
        payload["length"] = length
    if traversal_time is not None:
        payload["traversalTime"] = traversal_time
    if stair_count is not None:
        payload["stairCount"] = stair_count
    if max_slope is not None:
        payload["maxSlope"] = max_slope
    if min_width is not None:
        payload["minWidth"] = min_width
    if signposted_as:
        payload["signpostedAs"] = signposted_as
    if reversed_signposted_as:
        payload["reversedSignpostedAs"] = reversed_signposted_as
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitPathway: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def submit_gtfs_transfer(city_id: int, from_stop_id: str, to_stop_id: str, transfer_type: int,
                         min_transfer_time: int = None):
    """
    Calls the /gtfs/SubmitTransfer API endpoint.
    Creates or updates transfer rules between stops.
    
    Args:
        city_id (int): ID of the city this transfer belongs to (required)
        from_stop_id (str): Stop ID where connection begins (required)
        to_stop_id (str): Stop ID where connection ends (required)
        transfer_type (int): Type of connection (0-3) (required)
        min_transfer_time (int): Minimum time in seconds for transfer (optional)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/gtfs/SubmitTransfer"
    
    payload = {
        "cityId": city_id,
        "fromStopId": from_stop_id,
        "toStopId": to_stop_id,
        "transferType": int(transfer_type)
    }
    
    if min_transfer_time is not None:
        if not pandas.isna(min_transfer_time):
            payload["minTransferTime"] = int(min_transfer_time)
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitTransfer: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def submit_gtfs_translation(city_id: int, table_name: str, field_name: str, language: str,
                            translation: str, record_id: str = None,
                            record_sub_id: str = None, field_value: str = None):
    """
    Calls the /gtfs/SubmitTranslation API endpoint.
    Creates or updates translations for GTFS fields.
    
    Args:
        city_id (int): ID of the city this translation belongs to (required)
        table_name (str): Name of the table being translated (required)
        field_name (str): Name of the field being translated (required)
        language (str): Language code for this translation (required)
        translation (str): Translated value (required)
        record_id (str): ID of the record being translated (optional)
        record_sub_id (str): Sub-ID for composite key (optional)
        field_value (str): Original value of the field (optional)
    
    Returns:
        dict: API response or None on error
    """
    url = f"{API_BASE_URL}/gtfs/SubmitTranslation"
    
    payload = {
        "cityId": city_id,
        "tableName": table_name,
        "fieldName": field_name,
        "language": language,
        "translation": translation
    }
    
    if record_id:
        payload["recordId"] = record_id
    if record_sub_id:
        payload["recordSubId"] = record_sub_id
    if field_value:
        payload["fieldValue"] = field_value
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling SubmitTranslation: {e}")
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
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

def insert_agencies(city_id: int, agencies_df) -> None:
    for agency in agencies_df.itertuples():
        agency_id = agency.agency_id
        agency_name = agency.agency_name
        agency_url = agency.agency_url
        agency_timezone = agency.agency_timezone
        print(f"Agency ID: {agency_id}, Name: {agency_name}, URL: {agency_url}, Timezone: {agency_timezone}")
        
        # Use the new GTFS agency endpoint
        submit_gtfs_agency(
            city_id=city_id,
            agency_id=agency_id,
            agency_name=agency_name,
            agency_url=agency_url,
            agency_timezone=agency_timezone
        )
    
def insert_calendars(city_id: int, calendars_df) -> None:
    for calendar in calendars_df.itertuples():
        service_id = calendar.service_id
        print(f"Service ID: {service_id}")
        monday = calendar.monday
        tuesday = calendar.tuesday
        wednesday = calendar.wednesday
        thursday = calendar.thursday
        friday = calendar.friday
        saturday = calendar.saturday
        sunday = calendar.sunday
        start_date = calendar.start_date
        end_date = calendar.end_date
        print(f"  Monday: {monday}, Tuesday: {tuesday}, Wednesday: {wednesday}, Thursday: {thursday}, Friday: {friday}, Saturday: {saturday}, Sunday: {sunday}, Start Date: {start_date}, End Date: {end_date}")
        
        # Use the new GTFS calendar endpoint
        submit_gtfs_calendar(
            city_id=city_id,
            service_id=service_id,
            monday=int(monday),
            tuesday=int(tuesday),
            wednesday=int(wednesday),
            thursday=int(thursday),
            friday=int(friday),
            saturday=int(saturday),
            sunday=int(sunday),
            start_date=start_date,
            end_date=end_date
        )

def insert_calendar_dates(city_id: int, calendar_dates_df) -> None:
    for index, calendar_date in calendar_dates_df.iterrows():
        service_id = calendar_date.service_id
        date = calendar_date.date
        exception_type = int(calendar_date.exception_type)
        if (index % 100) == 0:
            print(f"Processing calendar date {index}: Service ID={service_id}, Date={date}, Exception Type={exception_type}")
        
        # Use the new GTFS calendar date endpoint
        submit_gtfs_calendar_date(
            city_id=city_id,
            service_id=service_id,
            date=date,
            exception_type=exception_type
        )

def insert_gtfs_shapes(city_id: int, shapes_df) -> None:
    if (shapes_df is None) or shapes_df.empty:
        print("No shapes to insert.")
        return
    for index, shape in shapes_df.iterrows():
        shape_id = shape.shape_id
        shape_pt_lat = shape.shape_pt_lat
        shape_pt_lon = shape.shape_pt_lon
        shape_pt_sequence = int(shape.shape_pt_sequence)
        shape_dist_traveled = getattr(shape, 'shape_dist_traveled', None)
        if (index % 100) == 0:
            print(f"Shape ID: {shape_id}, Lat: {shape_pt_lat}, Lon: {shape_pt_lon}, Sequence: {shape_pt_sequence}, Dist Traveled: {shape_dist_traveled}")
        
        # Use the new GTFS shape endpoint
        submit_gtfs_shape(
            city_id=city_id,
            shape_id=shape_id,
            shape_pt_lat=shape_pt_lat,
            shape_pt_lon=shape_pt_lon,
            shape_pt_sequence=shape_pt_sequence,
            shape_dist_traveled=shape_dist_traveled
        )

def insert_gtfs_stops(city_id: int, stops_df) -> None:
    if (stops_df is None) or stops_df.empty:
        print("No stops to insert.")
        return
    for index, stop in stops_df.iterrows():
        stop_id = stop.stop_id
        stop_name = stop.stop_name
        stop_lat = stop.stop_lat
        stop_lon = stop.stop_lon

        stop_code = getattr(stop, 'stop_code', '')
        stop_desc = getattr(stop, 'stop_desc', '')
        zone_id = getattr(stop, 'zone_id', '')
        stop_url = getattr(stop, 'stop_url', '')
        location_type = getattr(stop, 'location_type', -1)
        parent_station = getattr(stop, 'parent_station', '')
        stop_timezone = getattr(stop, 'stop_timezone', 'Pacific/Auckland')
        wheelchair_boarding = int(getattr(stop, 'wheelchair_boarding', 0))
        
        if (index % 100) == 0:
            print(f"Stop ID: {stop_id}, Name: {stop_name}, Lat: {stop_lat}, Lon: {stop_lon}")
        
        # Use the new GTFS stop endpoint
        submit_gtfs_stop(
            city_id=city_id,
            stop_id=stop_id,
            stop_name=stop_name,
            stop_lat=stop_lat,
            stop_lon=stop_lon,
            stop_code=stop_code,
            stop_desc=stop_desc,
            zone_id=zone_id,
            stop_url=stop_url,
            location_type=location_type,
            parent_station=parent_station,
            stop_timezone=stop_timezone,
            wheelchair_boarding=wheelchair_boarding
        )

def insert_gtfs_routes(city_id: int, routes_df) -> None:
    if (routes_df is None) or routes_df.empty:
        print("No routes to insert.")
        return
    for index, route in routes_df.iterrows():
        route_id = route.route_id
        route_short_name = route.route_short_name
        route_long_name = route.route_long_name
        route_type = route.route_type
        agency_id = getattr(route, 'agency_id', None)
        
        if (index % 100) == 0:
            print(f"Route ID: {route_id}, Short Name: {route_short_name}, Long Name: {route_long_name}, Type: {route_type}")
        
        # Use the new GTFS route endpoint
        submit_gtfs_route(
            city_id=city_id,
            route_id=route_id,
            route_short_name=route_short_name,
            route_long_name=route_long_name,
            route_type=route_type,
            agency_id=agency_id
        )

def insert_gtfs_fare_attributes(city_id: int, fare_attributes_df) -> None:
    if (fare_attributes_df is None) or fare_attributes_df.empty:
        print("No fare attributes to insert.")
        return
    for fare_attribute in fare_attributes_df.itertuples():
        fare_id = fare_attribute.fare_id
        price = fare_attribute.price
        currency_type = fare_attribute.currency_type
        payment_method = fare_attribute.payment_method
        transfers = getattr(fare_attribute, 'transfers', None)
        agency_id = getattr(fare_attribute, 'agency_id', None)
        transfer_duration = getattr(fare_attribute, 'transfer_duration', None)
        print(f"Fare ID: {fare_id}, Price: {price}, Currency: {currency_type}, Payment Method: {payment_method}")

        # Use the new GTFS fare attribute endpoint
        submit_gtfs_fare_attribute(
            city_id=city_id,
            fare_id=fare_id,
            price=price,
            currency_type=currency_type,
            payment_method=payment_method,
            transfers=transfers,
            agency_id=agency_id,
            transfer_duration=transfer_duration
        )

def insert_gtfs_trips(city_id: int, trips_df) -> None:
    if (trips_df is None) or trips_df.empty:
        print("No trips to insert.")
        return
    for index, trip in trips_df.iterrows():
        trip_id = trip.trip_id
        route_id = trip.route_id
        service_id = trip.service_id
        trip_headsign = getattr(trip, 'trip_headsign', None)
        trip_short_name = getattr(trip, 'trip_short_name', None)
        direction_id = int(getattr(trip, 'direction_id', None))
        block_id = getattr(trip, 'block_id', None)
        shape_id = getattr(trip, 'shape_id', None)
        wheelchair_accessible = int(getattr(trip, 'wheelchair_accessible', None))
        bikes_allowed = int(getattr(trip, 'bikes_allowed', None))
        
        if (index % 100) == 0:  
            print(f"Trip ID: {trip_id}, Route ID: {route_id}, Service ID: {service_id}")
        
        # Use the new GTFS trip endpoint
        submit_gtfs_trip(
            city_id=city_id,
            route_id=route_id,
            service_id=service_id,
            trip_id=trip_id,
            trip_headsign=trip_headsign,
            trip_short_name=trip_short_name,
            direction_id=direction_id,
            block_id=block_id,
            shape_id=shape_id,
            wheelchair_accessible=wheelchair_accessible,
            bikes_allowed=bikes_allowed
        )

def insert_gtfs_stop_times(city_id: int, stop_times_df) -> None:
    if (stop_times_df is None) or stop_times_df.empty:
        print("No stop times to insert.")
        return
    for index, stop_time in stop_times_df.iterrows():
        trip_id = stop_time.trip_id
        arrival_time = stop_time.arrival_time
        departure_time = stop_time.departure_time
        stop_id = stop_time.stop_id
        stop_sequence = stop_time.stop_sequence
        stop_headsign = getattr(stop_time, 'stop_headsign', None)
        pickup_type = getattr(stop_time, 'pickup_type', None)
        drop_off_type = getattr(stop_time, 'drop_off_type', None)
        shape_dist_traveled = getattr(stop_time, 'shape_dist_traveled', None)
        timepoint = getattr(stop_time, 'timepoint', None)
        
        if (index % 100) == 0:
            print(f"Stop Time - Trip ID: {trip_id}, Stop ID: {stop_id}, Arrival: {arrival_time}, Departure: {departure_time}")
        
        # Use the new GTFS stop time endpoint
        submit_gtfs_stop_time(
            city_id=city_id,
            trip_id=trip_id,
            arrival_time=arrival_time,
            departure_time=departure_time,
            stop_id=stop_id,
            stop_sequence=stop_sequence,
            stop_headsign=stop_headsign,
            pickup_type=pickup_type,
            drop_off_type=drop_off_type,
            shape_dist_traveled=shape_dist_traveled,
            timepoint=timepoint
        )

def insert_gtfs_transfers(city_id: int, transfers_df) -> None:
    if (transfers_df is None) or transfers_df.empty:
        print("No transfers to insert.")
        return
    for transfer in transfers_df.itertuples():
        from_stop_id = transfer.from_stop_id
        to_stop_id = transfer.to_stop_id
        transfer_type = transfer.transfer_type
        min_transfer_time = getattr(transfer, 'min_transfer_time', None)
        
        print(f"Transfer - From Stop ID: {from_stop_id}, To Stop ID: {to_stop_id}, Type: {transfer_type}")
        
        # Use the new GTFS transfer endpoint
        submit_gtfs_transfer(
            city_id=city_id,
            from_stop_id=from_stop_id,
            to_stop_id=to_stop_id,
            transfer_type=transfer_type,
            min_transfer_time=min_transfer_time
        )

def insert_gtfs_frequencies(city_id: int, frequencies_df) -> None:
    if (frequencies_df is None) or frequencies_df.empty:
        print("No frequencies to insert.")
        return
    for frequency in frequencies_df.itertuples():
        trip_id = frequency.trip_id
        start_time = frequency.start_time
        end_time = frequency.end_time
        headway_secs = frequency.headway_secs
        exact_times = getattr(frequency, 'exact_times', None)
        
        print(f"Frequency - Trip ID: {trip_id}, Start Time: {start_time}, End Time: {end_time}, Headway Secs: {headway_secs}")
        
        # Use the new GTFS frequency endpoint
        submit_gtfs_frequency(
            city_id=city_id,
            trip_id=trip_id,
            start_time=start_time,
            end_time=end_time,
            headway_secs=headway_secs,
            exact_times=exact_times
        )

def insert_gtfs_fare_rules(city_id: int, fare_rules_df) -> None:
    if (fare_rules_df is None) or fare_rules_df.empty:
        print("No fare rules to insert.")
        return
    for fare_rule in fare_rules_df.itertuples():
        fare_id = fare_rule.fare_id
        route_id = getattr(fare_rule, 'route_id', None)
        origin_id = getattr(fare_rule, 'origin_id', None)
        destination_id = getattr(fare_rule, 'destination_id', None)
        contains_id = getattr(fare_rule, 'contains_id', None)
        
        print(f"Fare Rule - Fare ID: {fare_id}, Route ID: {route_id}")
        
        # Use the new GTFS fare rule endpoint
        submit_gtfs_fare_rule(
            city_id=city_id,
            fare_id=fare_id,
            route_id=route_id,
            origin_id=origin_id,
            destination_id=destination_id,
            contains_id=contains_id
        )

def insert_gtfs_feed_info(city_id: int, feed_info_df) -> None:
    if (feed_info_df is None) or feed_info_df.empty:
        print("No feed info to insert.")
        return
    for feed_info in feed_info_df.itertuples():
        feed_publisher_name = feed_info.feed_publisher_name
        feed_publisher_url = feed_info.feed_publisher_url
        feed_lang = feed_info.feed_lang
        default_lang = getattr(feed_info, 'default_lang', None)
        feed_start_date = getattr(feed_info, 'feed_start_date', None)
        feed_end_date = getattr(feed_info, 'feed_end_date', None)
        feed_version = getattr(feed_info, 'feed_version', None)
        feed_contact_email = getattr(feed_info, 'feed_contact_email', None)
        feed_contact_url = getattr(feed_info, 'feed_contact_url', None)

        if len(feed_start_date) == 8 and '-' not in feed_start_date:
            feed_start_date = f"{feed_start_date[:4]}-{feed_start_date[4:6]}-{feed_start_date[6:]}"
        if len(feed_end_date) == 8 and '-' not in feed_end_date:
            feed_end_date = f"{feed_end_date[:4]}-{feed_end_date[4:6]}-{feed_end_date[6:]}"

        print(f"Feed Info - Publisher: {feed_publisher_name}, URL: {feed_publisher_url}, Lang: {feed_lang}")
        
        # Use the new GTFS feed info endpoint
        submit_gtfs_feed_info(
            city_id=city_id,
            feed_publisher_name=feed_publisher_name,
            feed_publisher_url=feed_publisher_url,
            feed_lang=feed_lang,
            default_lang=default_lang,
            feed_start_date=feed_start_date,
            feed_end_date=feed_end_date,
            feed_version=feed_version,
            feed_contact_email=feed_contact_email,
            feed_contact_url=feed_contact_url
        )

#---------------------------------------------------------------------------
def process_gtfs_static_data(city_id: int, gtfs_static_link: str) -> None:
    """
    Downloads and processes GTFS static data for a given city.
    
    Args:
        city_id (int): ID of the city
    """
    feed = gk.read_feed(gtfs_static_link, dist_units="km")
    description = feed.describe()
    print(description)

    # 1. agencies
    #insert_agencies(city_id, feed.agency)

    # 2. calendars
    # insert_calendars(city_id, feed.calendar)

    # 3. calendar_dates
    # insert_calendar_dates(city_id, feed.calendar_dates)

    # 4. shapes
    # insert_gtfs_shapes(city_id, feed.shapes)

    # 5. stops
    # insert_gtfs_stops(city_id, feed.stops)

    # 6. routes
    # insert_gtfs_routes(city_id, feed.routes)

    # 7. fare_attributes
    # insert_gtfs_fare_attributes(city_id, feed.fare_attributes)

    # 8. trips
    # insert_gtfs_trips(city_id, feed.trips)

    # 9. stop_times
    insert_gtfs_stop_times(city_id, feed.stop_times)

    # 10. transfers
    insert_gtfs_transfers(city_id, feed.transfers)

    # 11. frequencies
    insert_gtfs_frequencies(city_id, feed.frequencies)

    # 12. fare_rules
    insert_gtfs_fare_rules(city_id, feed.fare_rules)

    # 13. feed_info
    insert_gtfs_feed_info(city_id, feed.feed_info)

    # 2. Iterate through each row in the 'routes' DataFrame
    # print("Iterating through routes using iterrows():")
    # for index, route in feed.routes.iterrows():
    #     # 'route' is a Pandas Series
    #     route_id = route['route_id']
    #     short_name = route['route_short_name']
    #     long_name = route['route_long_name']
    #     agency_id = route['agency_id']
    #     route_type = route['route_type']
    #     print(f"  Route ID: {route_id}, Short Name: {short_name}, Long Name: {long_name}, Agency ID: {agency_id}, Route Type: {route_type}")
        
    #     # Use the new GTFS route endpoint
    #     submit_gtfs_route(
    #         city_id=city_id,
    #         route_id=route_id,
    #         route_short_name=short_name,
    #         route_long_name=long_name,
    #         route_type=route_type,
    #         agency_id=agency_id
    #     )

        # Legacy method (commented out):
        # submit_route(
        #     route_id=route_id,
        #     city_id=city_id, 
        #     short_name=short_name,
        #     route_type=route_type,
        #     long_name=long_name,
        #     agency_id=agency_id
        # )
    
        
        # Legacy method (commented out):
        # submit_calendar(
        #     service_id=service_id,
        #     city_id=city_id,
        #     monday=bool(monday),
        #     tuesday=bool(tuesday),
        #     wednesday=bool(wednesday),
        #     thursday=bool(thursday),
        #     friday=bool(friday),
        #     saturday=bool(saturday),
        #     sunday=bool(sunday),
        #     start_date=start_date,
        #     end_date=end_date
        # )
        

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

        if (city_id == 2):
            process_gtfs_static_data(city_id, city['GTFSStaticLink'])

            


if __name__ == "__main__":
    main()