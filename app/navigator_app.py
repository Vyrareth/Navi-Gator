from flask import Flask, current_app, jsonify, render_template, request
from http.client import HTTPException
from json import JSONDecodeError
from queue import Queue
from threading import Lock, Thread
from typing import Any, Callable
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request as UrlRequest, urlopen
from uuid import uuid4
import importlib.util
import json
import math
import os
import sqlite3
import time
from pathlib import Path
###Added by Don - Manages address-address navigation. 
from geopy.exc import GeocoderServiceError, GeocoderTimedOut
from geopy.geocoders import Nominatim

app = Flask(__name__) #using flask to create a web application for routing and navigation
app.config["DATABASE"] = Path(__file__).with_name("test_navigation.db")

geocoder=Nominatim(user_agent="Navi-Gator class project (Rutgers SWE)",timeout=15) ###Added by Don, helps with a-a nav. (Nominatim asks apps to identify themselves; generic names get blocked.)

###Address lookups only search the Camden County area (with a small margin), so "Cooper Street"
###finds Camden's Cooper Street instead of one in London or South Carolina.
CAMDEN_COUNTY_VIEWBOX=[(40.02,-75.20),(39.58,-74.70)] ###(north-west corner, south-east corner) as (lat, lon)
_geocodeCache: dict[str, tuple[float,float]] = {} ###address (lowercase) -> (lat, lon); Plan and Save reuse one lookup
_geocodeLock=Lock()
_lastGeocodeTime=0.0

request_module_path = Path(__file__).with_name("route_rating.py")
request_module_spec = importlib.util.spec_from_file_location(
    "request_copy",
    request_module_path,
)
if request_module_spec is None or request_module_spec.loader is None:
    raise ImportError(f"Could not load route utilities from {request_module_path}.")
Request = importlib.util.module_from_spec(request_module_spec)
request_module_spec.loader.exec_module(Request)


###Kinds of map results that are real destinations (a mall, a school, a park, a building), as opposed to
###census areas and place-name entries. Nominatim reports this as the result's "class".
REAL_PLACE_CLASSES={"shop","amenity","building","tourism","leisure","office","craft","healthcare",
                    "historic","landuse","man_made","aeroway","railway","public_transport","club","sport"}

def _pickPlace(query: str, pool: list) -> Any:
    ###"Cherry Hill Mall" returns a census area named after the mall before the mall itself.
    ###When a result is named exactly what the driver typed and is a real place, prefer it;
    ###otherwise keep the first result, so towns like "Haddonfield" still resolve to the town.
    if not pool:
        return None
    wanted=query.split(",")[0].strip().lower()
    sameName=[m for m in pool if m.address.split(",")[0].strip().lower()==wanted]
    realPlace=next((m for m in sameName if (m.raw or {}).get("class") in REAL_PLACE_CLASSES), None)
    return realPlace or pool[0]

###Grabs geocoder address.
def geocodeAddress(address: str) -> tuple[float,float]:
    global _lastGeocodeTime
    cleaned=address.strip()
    if not cleaned:
        raise ValueError("Address may not be empty")

    cacheKey=" ".join(cleaned.lower().split())
    with _geocodeLock:
        if cacheKey in _geocodeCache: ###Already looked up (e.g. during Plan Trip): no second request on Save.
            return _geocodeCache[cacheKey]

        waitTime=1.0-(time.monotonic()-_lastGeocodeTime) ###Nominatim allows at most 1 request per second.
        if waitTime>0:
            time.sleep(waitTime)
        try:
            matches=geocoder.geocode(
                cleaned,
                viewbox=CAMDEN_COUNTY_VIEWBOX,
                bounded=True, ###only return results inside the Camden County box
                country_codes="us",
                exactly_one=False,
                limit=5,
            ) or []
        except (GeocoderTimedOut, GeocoderServiceError) as error:
            raise ValueError(f"Geocoding failed for '{cleaned}':{error}") from error
        finally:
            _lastGeocodeTime=time.monotonic()

        ###The box also covers part of Philadelphia, so prefer Camden County, then anywhere in NJ.
        pool=[m for m in matches if "Camden County" in m.address] \
            or [m for m in matches if "New Jersey" in m.address] \
            or matches
        location=_pickPlace(cleaned, pool)

        if location is None:
            raise ValueError(
                f"Couldn't find '{cleaned}' in the Camden County area. "
                "Try adding the town, e.g. 'Cooper Street, Camden'."
            )

        lat=float(location.latitude)
        lon=float(location.longitude)

        if not (-90<=lat<=90 and -180<=lon<=180):
            raise ValueError(f"Geocoded coordinates out of range for : {cleaned}")

        _geocodeCache[cacheKey]=(lat, lon)
        return lat, lon


MAX_ROUTE_CANDIDATES = 3 #number of routes shown to the user and compared by the CNN
DETOUR_OFFSET = 0.2 #how far the detour point sits off the straight start-end line (fraction of trip length); from Nitin's version


def _parse_osrm_route(route: Any) -> dict[str, Any]: #validates one OSRM route and keeps only the fields the app uses
    if not isinstance(route, dict): #check if the route is a dictionary
        raise ValueError("The routing service returned an invalid route.")
    geometry = route.get("geometry") #extract the geometry of the route
    distance = route.get("distance") #extract the distance of the route
    duration = route.get("duration") #extract the duration of the route
    legs = route.get("legs") #extract the legs of the route
    if (
        not isinstance(geometry, dict) #check if the geometry is a dictionary
        or not isinstance(distance, (int, float)) #check if the distance is a number
        or not isinstance(duration, (int, float)) #check if the duration is a number
        or not isinstance(legs, list) #check if the legs are a list
    ):
        raise ValueError("The routing service returned an incomplete route.")

    return { #returns the route as a dictionary containing geometry, distance, duration, and legs
        "geometry": geometry,
        "distance": distance,
        "duration": duration,
        "legs": legs,
    }


def _request_osrm_routes( #sends one request to OSRM and returns every route it gives back
    points: list[tuple[float, float]], #(longitude, latitude) pairs: start, optional detour point, end
    alternatives: int = 0, #how many alternative routes to ask OSRM for (0 = just the best one)
) -> list[dict[str, Any]]:
    coordinates = ";".join(f"{lon},{lat}" for lon, lat in points) #format the coordinates as a string for the OSRM API
    url = (
        "https://router.project-osrm.org/route/v1/driving/" #OSRM API endpoint for fetching driving routes
        f"{coordinates}?overview=full&geometries=geojson&steps=true"
    )
    if alternatives:
        url += f"&alternatives={alternatives}"

    with urlopen(url, timeout=15) as response: #send a request to the OSRM API with a timeout of 15 seconds
        data = json.loads(response.read()) #parse the JSON response from the OSRM API

    if not isinstance(data, dict): #check if the response is a dictionary
        raise ValueError("The routing service returned an invalid response.")
    routes = data.get("routes") #extract the list of routes from the response
    if data.get("code") != "Ok" or not isinstance(routes, list): #check if the response is valid and contains routes
        return []
    return [_parse_osrm_route(route) for route in routes]


def _is_duplicate_route(route: dict[str, Any], existing: list[dict[str, Any]]) -> bool: #true when a route is basically one we already have
    for other in existing:
        same_distance = abs(route["distance"] - other["distance"]) <= max(50, other["distance"] * 0.01) #within 1% (or 50 m)
        same_duration = abs(route["duration"] - other["duration"]) <= max(30, other["duration"] * 0.01) #within 1% (or 30 s)
        if same_distance and same_duration:
            return True
    return False


###Ported from Nitin (nitin-frontend branch): ask OSRM for up to 3 routes, and if it returns fewer,
###force extra ones through a detour point to the side of the straight start-end line.
def fetch_routes( #function to fetch up to MAX_ROUTE_CANDIDATES routes from the OSRM routing service
        #floating point numbers representing geographic coordinates
    start_longitude: float,
    start_latitude: float,
    end_longitude: float,
    end_latitude: float,
) -> list[dict[str, Any]]: #returns the routes, fastest first; empty list if no route is found
    start = (start_longitude, start_latitude)
    end = (end_longitude, end_latitude)

    routes: list[dict[str, Any]] = []
    for route in _request_osrm_routes([start, end], alternatives=MAX_ROUTE_CANDIDATES):
        if len(routes) < MAX_ROUTE_CANDIDATES and not _is_duplicate_route(route, routes):
            routes.append(route)
    if not routes:
        return []

    # Detour points: halfway along the trip, pushed sideways (left, then right) by DETOUR_OFFSET of the trip length.
    mid_lon = (start_longitude + end_longitude) / 2
    mid_lat = (start_latitude + end_latitude) / 2
    lon_diff = end_longitude - start_longitude
    lat_diff = end_latitude - start_latitude
    for side in (1, -1):
        if len(routes) >= MAX_ROUTE_CANDIDATES:
            break
        detour = (
            mid_lon + side * lat_diff * DETOUR_OFFSET,
            mid_lat - side * lon_diff * DETOUR_OFFSET,
        )
        try:
            detour_routes = _request_osrm_routes([start, detour, end])
        except (HTTPException, OSError, URLError, TimeoutError, JSONDecodeError, ValueError):
            continue #a failed detour shouldn't lose the routes we already have
        if detour_routes and not _is_duplicate_route(detour_routes[0], routes):
            routes.append(detour_routes[0])

    return routes


def fetch_route( #kept for anything that still expects a single route: returns the fastest one
    start_longitude: float,
    start_latitude: float,
    end_longitude: float,
    end_latitude: float,
) -> dict[str, Any] | None:
    routes = fetch_routes(start_longitude, start_latitude, end_longitude, end_latitude)
    return routes[0] if routes else None

#class file for managing a queue of route requests
class RouteRequestQueue:
    def __init__(
        self,
        route_fetcher: Callable[ #function type for fetching routes
            [float, float, float, float], list[dict[str, Any]] #takes four floats as input and returns a list of routes
        ] = fetch_routes,
    ) -> None: #constructor for the RouteRequestQueue class
        self._jobs: dict[str, dict[str, Any]] = {} #dictionary to store job information
        self._queue: Queue[tuple[str, tuple[float, float, float, float]]] = Queue() #queue to store job IDs and their coordinates
        self._lock = Lock() #lock for thread-safe access to the jobs dictionary
        self._worker_started = False #flag to indicate if the worker thread has been started
        self._route_fetcher = route_fetcher #function to fetch routes

    def enqueue( #function to add a new route request to the queue
        self, coordinates: tuple[float, float, float, float], #coordinates of the route request
        endpoints: dict[str, Any] | None = None, #the exact start/end points, returned to the page for its markers
    ) -> str: #returns the job ID of the enqueued route request
        job_id = uuid4().hex #generate a unique job ID for the route request
        with self._lock: #acquire the lock to ensure thread-safe access to the jobs dictionary
            self._jobs[job_id] = {"id": job_id, "status": "queued"} #add the job to the jobs dictionary
            if endpoints:
                self._jobs[job_id]["endpoints"] = endpoints
            self._queue.put((job_id, coordinates)) #add the job to the queue
            if not self._worker_started: #check if the worker thread has been started
                self._worker_started = True #mark the worker thread as started
                Thread(target=self._process_jobs, daemon=True).start() #start the worker thread
        return job_id #return the job ID of the enqueued route request

    def get(self, job_id: str) -> dict[str, Any] | None: #function to retrieve the status of a job by its ID
        with self._lock: #acquire the lock to ensure thread-safe access to the jobs dictionary
            job = self._jobs.get(job_id) #get the job from the jobs dictionary
            return dict(job) if job is not None else None #return a copy of the job if it exists, otherwise return None

    def _process_jobs(self) -> None: #function to process jobs from the queue
        while True: #continuously process jobs from the queue
            job_id, coordinates = self._queue.get() #get the next job from the queue
            with self._lock: #acquire the lock to update the job status
                self._jobs[job_id]["status"] = "processing" #mark the job as processing
            try:
                routes = self._route_fetcher(*coordinates) #fetch up to 3 routes using the route fetcher function
            except (
                HTTPException,
                OSError,
                URLError,
                TimeoutError,
                JSONDecodeError,
                ValueError,
            ) as error: #catch various exceptions that may occur during route fetching
                with self._lock: #acquire the lock to update the job status
                    self._jobs[job_id].update(
                        status="failed",
                        error=f"Route lookup failed: {error}",
                    )
            else: #if no exception occurred, update the job status to completed
                with self._lock: #acquire the lock to update the job status
                    self._jobs[job_id].update(
                        status="completed",
                        routes=routes, #all candidates, fastest first
                        route=routes[0] if routes else None, #fastest route, kept for older pages
                    )
            finally: #ensure the job is marked as done in the queue
                self._queue.task_done()


app.config["ROUTE_REQUEST_QUEUE"] = RouteRequestQueue() #initialize the route request queue in the application configuration


def get_db_connection(): #function used to connect to the SQLite database
    db_path = current_app.config["DATABASE"]
    connection = sqlite3.connect(db_path) #create a connection to the SQLite database
    connection.row_factory = sqlite3.Row #enable row factory to access columns by name
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL
        )
        """
    )
    return connection #return the database connection

def getOrCreateLocationID(connection:sqlite3.Connection,payload: dict[str,Any],id_key:str,address_key:str)-> int:
    address=payload.get(address_key)
    if address is not None:
        if not isinstance(address,str) or not address.strip():
            raise ValueError(f"{address_key} must be a nonempty string")
        cleaned=address.strip()
        ###Reuse a saved location with the same name. (The existing locations table has no UNIQUE rule on
        ###name, so INSERT OR IGNORE alone added a duplicate on every save.)
        row=connection.execute(
            "SELECT id FROM locations WHERE trim(name) = ? COLLATE NOCASE ORDER BY id LIMIT 1",(cleaned,)).fetchone()
        if row is not None:
            return int(row["id"])
        lat,lon=geocodeAddress(cleaned)
        cursor=connection.execute(
            """
            INSERT INTO locations (name, latitude, longitude)
            VALUES (?,?,?)
            """,(cleaned,lat,lon))
        return int(cursor.lastrowid)

    loc_id=payload.get(id_key)
    if type(loc_id) is not int:
        raise ValueError(f"Provide a valid '{address_key}' string or '{id_key}' integer.")
    row=connection.execute(
        "SELECT id FROM locations WHERE id = ?",(loc_id,)).fetchone()  # trailing comma = 1-item tuple
    if row is None:
        raise LookupError("One or both locations were not found.")
    return int(row["id"])
        

@app.route("/") 
def home():
    connection = get_db_connection() #get a connection to the SQLite database
    try:
        locations = connection.execute("SELECT * FROM locations").fetchall()
    finally:
        connection.close()

    return render_template("index.html", locations=locations)

@app.route("/locations")
def get_locations():
    connection = get_db_connection() #get a connection to the SQLite database

    try:
        locations = connection.execute( #execute a SQL query to fetch all locations from the database
            "SELECT * FROM locations"
            ).fetchall() #fetch all locations from the database
        
        return jsonify([dict(location) for location in locations]) #return the locations as a JSON response
    finally:
        connection.close() #close the database connection


###---------------------------------------------------------------------------
### Recent trips, rated-area map overlay and address suggestions (Vy, Nov 27 2026)
###---------------------------------------------------------------------------

@app.route("/api/recent-trips") #the last few rated trips, newest first, for the "Recent trips" list
def get_recent_trips():
    connection = get_db_connection()
    try:
        rows = connection.execute(
            """
            SELECT r.id, s.name AS start_name, e.name AS end_name, r.created_at
            FROM saved_routes r
            JOIN locations s ON s.id = r.start_location_id
            JOIN locations e ON e.id = r.end_location_id
            WHERE r.id IN (SELECT MAX(id) FROM saved_routes GROUP BY start_location_id, end_location_id)
            ORDER BY r.id DESC
            LIMIT 6
            """
        ).fetchall()
    except sqlite3.OperationalError: ###no trips saved yet (table not created)
        return jsonify([])
    finally:
        connection.close()

    stored = {}
    try:
        with Request.ROUTE_STORAGE_PATH.open(encoding="utf-8") as storage_file:
            for record in json.load(storage_file).get("routes", []):
                if isinstance(record, dict) and isinstance(record.get("id"), int):
                    stored[record["id"]] = record
    except (OSError, JSONDecodeError, AttributeError):
        pass

    trips = []
    for row in rows:
        record = stored.get(row["id"], {})
        route = record.get("route") if isinstance(record.get("route"), dict) else {}
        summary = ", ".join(leg.get("summary", "") for leg in route.get("legs", []) if isinstance(leg, dict))
        via = next((part.strip() for part in summary.split(",") if part.strip()), None)
        trips.append({
            "id": row["id"],
            "start": row["start_name"],
            "end": row["end_name"],
            "created_at": row["created_at"],
            "via": via,
            "minutes": round(route["duration"] / 60) if isinstance(route.get("duration"), (int, float)) else None,
            "score": record.get("cnn_average") if isinstance(record.get("cnn_average"), (int, float)) else None,
        })
    return jsonify(trips)


###Sector corners in the sector DB are NJ State Plane feet (NAD83, US survey ft). The page's map needs
###latitude/longitude, so convert with the Transverse Mercator formulas (forward) plus Newton's method (inverse).
_GRS80_A = 6378137.0
_GRS80_E2 = (1 / 298.257222101) * (2 - 1 / 298.257222101)
_GRS80_EP2 = _GRS80_E2 / (1 - _GRS80_E2)
_NJ_LAT0 = math.radians(38 + 50 / 60)
_NJ_LON0 = math.radians(-74.5)
_US_FOOT_M = 1200 / 3937

def _meridianArc(phi: float) -> float:
    e2, e4, e6 = _GRS80_E2, _GRS80_E2 ** 2, _GRS80_E2 ** 3
    return _GRS80_A * ((1 - e2 / 4 - 3 * e4 / 64 - 5 * e6 / 256) * phi
        - (3 * e2 / 8 + 3 * e4 / 32 + 45 * e6 / 1024) * math.sin(2 * phi)
        + (15 * e4 / 256 + 45 * e6 / 1024) * math.sin(4 * phi) - (35 * e6 / 3072) * math.sin(6 * phi))

def _latLonToNjFeet(lat: float, lon: float) -> tuple[float, float]:
    phi = math.radians(lat)
    n = _GRS80_A / math.sqrt(1 - _GRS80_E2 * math.sin(phi) ** 2)
    t, c = math.tan(phi) ** 2, _GRS80_EP2 * math.cos(phi) ** 2
    a = (math.radians(lon) - _NJ_LON0) * math.cos(phi)
    x = 0.9999 * n * (a + (1 - t + c) * a ** 3 / 6 + (5 - 18 * t + t * t + 72 * c - 58 * _GRS80_EP2) * a ** 5 / 120)
    y = 0.9999 * (_meridianArc(phi) - _meridianArc(_NJ_LAT0) + n * math.tan(phi) * (a * a / 2
        + (5 - t + 9 * c + 4 * c * c) * a ** 4 / 24 + (61 - 58 * t + t * t + 600 * c - 330 * _GRS80_EP2) * a ** 6 / 720))
    return (x + 150000.0) / _US_FOOT_M, y / _US_FOOT_M

def _njFeetToLatLon(x: float, y: float) -> tuple[float, float]:
    lat, lon = 39.9, -75.0 ###start in Camden County, refine with Newton's method
    for _ in range(8):
        fx, fy = _latLonToNjFeet(lat, lon)
        dx, dy = x - fx, y - fy
        if abs(dx) < 0.01 and abs(dy) < 0.01:
            break
        h = 1e-5
        ax, ay = _latLonToNjFeet(lat + h, lon); bx, by = _latLonToNjFeet(lat, lon + h)
        j11, j12, j21, j22 = (ax - fx) / h, (bx - fx) / h, (ay - fy) / h, (by - fy) / h
        det = j11 * j22 - j12 * j21
        lat += (j22 * dx - j12 * dy) / det
        lon += (-j21 * dx + j11 * dy) / det
    return lat, lon

_coverageCache: dict[str, Any] = {}

@app.route("/api/coverage") #the rated area: one four-corner outline per map sector that has road photos
def get_coverage():
    dbPath = Request.SECTOR_DATABASE_PATH
    try:
        stamp = f"{dbPath}:{dbPath.stat().st_mtime}"
    except OSError:
        return jsonify(sectors=[])
    if _coverageCache.get("stamp") != stamp:
        connection = sqlite3.connect(dbPath)
        try:
            rows = connection.execute(
                """
                SELECT DISTINCT s.Sector_Name, s.Sector_Lleft_Long, s.Sector_Lleft_Lat, s.Sector_Uright_Long, s.Sector_Uright_Lat
                FROM Sector s JOIN Road r ON r.SectorID = s.SectorID JOIN Segments g ON g.RoadID = r.RoadID
                WHERE g.Photo_file IS NOT NULL
                """
            ).fetchall()
        finally:
            connection.close()
        sectors = []
        for name, left, bottom, right, top in rows:
            if None in (left, bottom, right, top):
                continue
            corners = [_njFeetToLatLon(left, bottom), _njFeetToLatLon(left, top), _njFeetToLatLon(right, top), _njFeetToLatLon(right, bottom)]
            sectors.append({"name": name, "corners": [[round(lat, 6), round(lon, 6)] for lat, lon in corners]})
        _coverageCache.update(stamp=stamp, sectors=sectors)
    return jsonify(sectors=_coverageCache["sectors"])


###Address suggestions while typing come from Photon (photon.komoot.io), an OpenStreetMap search built for
###search-as-you-type. (Nominatim's usage policy does not allow autocomplete, so it is only used on Find routes.)
_PHOTON_BBOX = "-75.20,39.58,-74.70,40.02" ###same Camden County box as the address lookup
_suggestCache: dict[str, list[dict[str, str]]] = {}
_PLACE_KIND = {
    "mall": "Mall", "retail": "Shopping area", "supermarket": "Supermarket", "school": "School", "college": "College",
    "university": "University", "hospital": "Hospital", "park": "Park", "library": "Library", "station": "Station",
    "restaurant": "Restaurant", "cafe": "Cafe", "fast_food": "Restaurant", "fuel": "Gas station", "bank": "Bank",
    "place_of_worship": "Place of worship", "townhall": "Town hall", "stadium": "Stadium", "house": "Address",
    "residential": "Street", "primary": "Road", "secondary": "Road", "tertiary": "Road", "trunk": "Highway",
    "city": "Town", "town": "Town", "village": "Town", "suburb": "Neighborhood", "neighbourhood": "Neighborhood",
    "hamlet": "Neighborhood", "census": "Census area", "administrative": "Town", "unclassified": "Road",
    "service": "Road", "living_street": "Street", "motorway": "Highway", "clinic": "Clinic", "fire_station": "Fire station",
}
_KEY_KIND = {"highway": "Road", "building": "Building", "shop": "Shop", "amenity": "Place", "healthcare": "Clinic",
             "leisure": "Park", "tourism": "Attraction", "office": "Office", "place": "Neighborhood", "boundary": "Area"}

@app.route("/api/address-suggest") #up to 5 address suggestions for what the driver is typing
def suggest_addresses():
    query = " ".join(request.args.get("q", "").split())[:100]
    if len(query) < 3:
        return jsonify([])
    key = query.lower()
    if key in _suggestCache:
        return jsonify(_suggestCache[key])
    url = "https://photon.komoot.io/api/?" + urlencode({"q": query, "limit": 8, "lang": "en", "bbox": _PHOTON_BBOX})
    try:
        with urlopen(UrlRequest(url, headers={"User-Agent": "Navi-Gator class project (Rutgers SWE)"}), timeout=6) as response:
            features = json.loads(response.read()).get("features", [])
    except (HTTPException, OSError, URLError, TimeoutError, JSONDecodeError, ValueError):
        return jsonify([]) ###suggestions are a convenience; typing an address still works without them

    ###real places first (the mall before the census area named after it), so duplicates keep the real one
    features = sorted((f for f in features if isinstance(f, dict)),
                      key=lambda f: (f.get("properties") or {}).get("osm_key") not in REAL_PLACE_CLASSES)
    results, seen = [], set()
    for feature in features:
        props = feature.get("properties", {}) if isinstance(feature, dict) else {}
        coords = (feature.get("geometry") or {}).get("coordinates") or []
        if props.get("state") != "New Jersey" or len(coords) != 2:
            continue
        street = " ".join(str(part) for part in (props.get("housenumber"), props.get("street")) if part)
        name = props.get("name") or street
        if not name:
            continue
        town = props.get("city") or props.get("district") or props.get("county") or ""
        label = ", ".join(part for part in (name, street if street and street != name else "", town) if part)
        if label.lower() in seen:
            continue
        seen.add(label.lower())
        kind = _PLACE_KIND.get(props.get("osm_value")) or _KEY_KIND.get(props.get("osm_key")) \
            or props.get("osm_value", "").replace("_", " ").capitalize()
        realPlace = props.get("osm_key") in REAL_PLACE_CLASSES
        results.append({"label": label, "kind": kind or "Place", "real": realPlace, "lat": coords[1], "lon": coords[0]})
    results = results[:5]
    with _geocodeLock: ###picking a suggestion then pressing Find routes uses exactly this point
        for item in results:
            _geocodeCache[" ".join(item["label"].lower().split())] = (item["lat"], item["lon"])
    payload = [{"label": item["label"], "kind": item["kind"]} for item in results]
    if len(_suggestCache) > 500:
        _suggestCache.clear()
    _suggestCache[key] = payload
    return jsonify(payload)


@app.route("/api/route-requests", methods=["POST"]) #endpoint to enqueue a new route request
def enqueue_route_request(): #function to handle the enqueueing of a new route request
    if not request.is_json:
        return jsonify(error="Expected a JSON request body."), 400 #return an error if the request body is not JSON

    payload = request.get_json()
    if not isinstance(payload, dict):
        return jsonify(error="Expected a JSON object."), 400 #return an error if the request body is not a JSON object
    '''NOTE OLD CODE HERE
    start_id = payload.get("start_id") #extract the start location ID from the request payload
    end_id = payload.get("end_id") #extract the end location ID from the request payload

    if type(start_id) is not int or type(end_id) is not int: #check if start_id and end_id are integers
        return jsonify(error="start_id and end_id must be integers."), 400 #return an error if start_id or end_id is not an integer
    if start_id == end_id: #check if start_id and end_id are the same
        return jsonify(error="Choose two different locations."), 400 #return an error if start_id and end_id are the same
    '''

    ### New code here
    start_address=payload.get("start_address")
    end_address=payload.get("end_address")

    if (isinstance(start_address,str) and isinstance(end_address,str) and start_address.strip().lower()==end_address.strip().lower()):
        return jsonify(error="Choose two different locations."),400
    ### end new code
    
    connection = get_db_connection()
    try:
        locations = connection.execute( #execute a SQL query to fetch the start and end locations from the database
            "SELECT id, latitude, longitude FROM locations").fetchall() #fetch the locations from the database
    finally:
        connection.close()

    locations_by_id = {location["id"]: location for location in locations} #create a dictionary of locations keyed by their ID
    try:
        if start_address is not None:
            if not isinstance(start_address, str) or not start_address.strip():
                return jsonify(error="start_address must be a non-empty string."), 400
            start_lat, start_lon = geocodeAddress(start_address)
        else:
            start_id = payload.get("start_id")
            if type(start_id) is not int:
                return jsonify(error="Provide a valid start_address or integer start_id."), 400
            if start_id not in locations_by_id:
                return jsonify(error="One or both locations were not found."), 404
            start_lat = float(locations_by_id[start_id]["latitude"])
            start_lon = float(locations_by_id[start_id]["longitude"])

        if end_address is not None:
            if not isinstance(end_address, str) or not end_address.strip():
                return jsonify(error="end_address must be a non-empty string."), 400
            end_lat, end_lon = geocodeAddress(end_address)
        else:
            end_id = payload.get("end_id")
            if type(end_id) is not int:
                return jsonify(error="Provide a valid end_address or integer end_id."), 400
            if end_id not in locations_by_id:
                return jsonify(error="One or both locations were not found."), 404
            end_lat = float(locations_by_id[end_id]["latitude"])
            end_lon = float(locations_by_id[end_id]["longitude"])
    except ValueError as error:
        return jsonify(error=str(error)), 400
    
    if (start_lat, start_lon) == (end_lat, end_lon):
        return jsonify(error="Choose two different locations."), 400

    coordinates = (  # create a tuple of coordinates for the route request
        start_lon,
        start_lat,
        end_lon,
        end_lat,
    )
    queue_service: RouteRequestQueue = current_app.config["ROUTE_REQUEST_QUEUE"]  # get the route request queue service
    endpoints = {"start": [start_lat, start_lon], "end": [end_lat, end_lon]}  # where the driver actually starts and ends
    job_id = queue_service.enqueue(coordinates, endpoints)  # enqueue the route request with the coordinates
    return jsonify(id=job_id, status="queued"), 202  # return the job ID and status as a JSON response


@app.route("/api/route-requests/<job_id>") #endpoint to get the status of a route request
def get_route_request(job_id: str): #function to handle the retrieval of a route request status
    queue_service: RouteRequestQueue = current_app.config["ROUTE_REQUEST_QUEUE"]
    job = queue_service.get(job_id)
    if job is None:
        return jsonify(error="Route request was not found."), 404 #return an error if the route request is not found
    return jsonify(job) #return the job details as a JSON response


@app.route("/api/saved-routes", methods=["POST"]) #endpoint to save a route
def save_route(): #function to handle the saving of a route
    if not request.is_json:
        return jsonify(error="Expected a JSON request body."), 400 #return an error if the request body is not JSON

    payload = request.get_json() #get the JSON payload from the request body
    if not isinstance(payload, dict): #check if the payload is a dictionary
        return jsonify(error="Expected a JSON object."), 400 #return an error if the request body is not a JSON object

    route_data = payload.get("route")
    route_candidates = payload.get("route_candidates", [route_data])
    if (
        not isinstance(route_candidates, list)
        or not route_candidates
        or len(route_candidates) > 5
        or any(not isinstance(candidate, dict) for candidate in route_candidates)
    ):
        return jsonify(error="route_candidates must contain between 1 and 5 route objects."), 400


    for candidate in route_candidates:
        candidate_distance = candidate.get("distance")
        candidate_duration = candidate.get("duration")
        if (
            not isinstance(candidate.get("geometry"), dict)
            or isinstance(candidate_distance, bool)
            or not isinstance(candidate_distance, (int, float))
            or not math.isfinite(candidate_distance)
            or isinstance(candidate_duration, bool)
            or not isinstance(candidate_duration, (int, float))
            or not math.isfinite(candidate_duration)
            or not isinstance(candidate.get("legs"), list)
        ):
            return jsonify(error="A route candidate is incomplete or invalid."), 400

    try:
        route_selection = Request.select_best_route(
            route_candidates,
            database_path=Request.SECTOR_DATABASE_PATH,
        )
    except ValueError as error:
        return jsonify(error=str(error)), 400
    except Request.R2ConfigurationError as error:
        return jsonify(error=f"R2 image downloads are not configured: {error}"), 503
    except Request.R2DownloadError as error:
        return jsonify(error=f"R2 image downloads failed: {error}"), 502
    except Request.RoadClassifierError as error:
        return jsonify(error=f"Road classification failed: {error}"), 500

    route_data = route_selection["route"]
    segments = route_selection["segments"]

    validated_segments = []
    for index, segment in enumerate(segments):
        if not isinstance(segment, dict): #check if each segment is a dictionary
            return jsonify(error=f"Segment {index + 1} must be a JSON object."), 400 #return an error if the segment is not a JSON object

        road_name = segment.get("Roadname")
        start = segment.get("Start LatLon")
        end = segment.get("End LatLon")
        if (
            not isinstance(road_name, str) #check if road_name is a string
            or not road_name.strip() #check if road_name is not empty
            or not isinstance(start, list) #check if start is a list
            or len(start) != 2 #check if start has exactly 2 elements
            or not isinstance(end, list) #check if end is a list
            or len(end) != 2 #check if end has exactly 2 elements
        ):
            return jsonify(error=f"Segment {index + 1} has an invalid shape."), 400 #return an error if the segment has an invalid shape

        coordinates = (*start, *end)
        if any(
            isinstance(value, bool) #check if any coordinate is a boolean
            or not isinstance(value, (int, float)) #check if any coordinate is not a number
            for value in coordinates
        ):
            return jsonify(error=f"Segment {index + 1} has invalid coordinates."), 400 #return an error if the segment has invalid coordinates
        start_latitude, start_longitude, end_latitude, end_longitude = coordinates
        if (
            not -90 <= start_latitude <= 90 #check if start_latitude is within the valid range
            or not -180 <= start_longitude <= 180 #check if start_longitude is within the valid range
            or not -90 <= end_latitude <= 90 #check if end_latitude is within the valid range
            or not -180 <= end_longitude <= 180 #check if end_longitude is within the valid range
        ):
            return jsonify(error=f"Segment {index + 1} coordinates are out of range."), 400 #return an error if the segment coordinates are out of range
        if any(not math.isfinite(value) for value in coordinates): #check if any coordinate is not finite
            return jsonify(error=f"Segment {index + 1} has invalid coordinates."), 400 #return an error if the segment has invalid coordinates

        validated_segments.append( #add the validated segment to the list of validated segments
            (
                road_name.strip(),
                start_latitude,
                start_longitude,
                end_latitude,
                end_longitude,
            )
        )

    stored_segments = [
        {
            "Roadname": road_name,
            "Start LatLon": [start_latitude, start_longitude],
            "End LatLon": [end_latitude, end_longitude],
        }
        for road_name, start_latitude, start_longitude, end_latitude, end_longitude
        in validated_segments
    ]

    connection = get_db_connection() #get a database connection
    try:
        with connection: #use the connection as a context manager
            connection.execute( #execute the SQL command to create the saved_routes table if it doesn't exist
                """
                CREATE TABLE IF NOT EXISTS saved_routes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    start_location_id INTEGER NOT NULL REFERENCES locations(id),
                    end_location_id INTEGER NOT NULL REFERENCES locations(id),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.execute( #execute the SQL command to create the saved_route_segments table if it doesn't exist
                """
                CREATE TABLE IF NOT EXISTS saved_route_segments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    route_id INTEGER NOT NULL REFERENCES saved_routes(id) ON DELETE CASCADE,
                    segment_order INTEGER NOT NULL,
                    road_name TEXT NOT NULL,
                    start_latitude REAL NOT NULL,
                    start_longitude REAL NOT NULL,
                    end_latitude REAL NOT NULL,
                    end_longitude REAL NOT NULL,
                    UNIQUE (route_id, segment_order)
                )
                """
            )
            try:
                start_id = getOrCreateLocationID(
                    connection, payload, "start_id", "start_address"
                )
                end_id = getOrCreateLocationID(
                    connection, payload, "end_id", "end_address"
                )
            except LookupError as error:
                return jsonify(error=str(error)), 404
            except ValueError as error:
                return jsonify(error=str(error)), 400

            if start_id == end_id:  # check if start_id and end_id are the same
                return jsonify(error="Choose two different locations."), 400

            cursor = connection.execute(  # execute the SQL command to insert a new saved route
                """
                INSERT INTO saved_routes (start_location_id, end_location_id)
                VALUES (?, ?)
                """,
                (start_id, end_id),
            )
            route_id = cursor.lastrowid  # get the ID of the newly inserted saved route
            connection.executemany(  # execute the SQL command to insert the saved route segments
                """
                INSERT INTO saved_route_segments (
                    route_id, segment_order, road_name,
                    start_latitude, start_longitude, end_latitude, end_longitude
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (route_id, order, *segment)  # create a tuple for each segment with the route ID, segment order, and segment details
                    for order, segment in enumerate(validated_segments)  # enumerate the validated segments to get the order and segment details
                ],
            )
    finally:
        connection.close()




    '''
    """ OLD CODE
            locations = connection.execute(
                "SELECT id FROM locations WHERE id IN (?, ?)",
                (start_id, end_id),
            ).fetchall() #fetch all the locations with the given start and end IDs
            if len(locations) != 2: #check if both locations were found
                return jsonify(error="One or both locations were not found."), 404 #return an error if one or both locations were not found

            cursor = connection.execute( #execute the SQL command to insert a new saved route
                """
                INSERT INTO saved_routes (start_location_id, end_location_id)
                VALUES (?, ?)
                """,
                (start_id, end_id),
            )
            route_id = cursor.lastrowid #get the ID of the newly inserted saved route
            connection.executemany( #execute the SQL command to insert the saved route segments
                """
                INSERT INTO saved_route_segments (
                    route_id, segment_order, road_name,
                    start_latitude, start_longitude, end_latitude, end_longitude
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (route_id, order, *segment) #create a tuple for each segment with the route ID, segment order, and segment details
                    for order, segment in enumerate(validated_segments) #enumerate the validated segments to get the order and segment details
                ],
            )
    finally:
        connection.close()
    """
    '''

    route_save_result = Request.save_route(
        route_data,
        route_id=route_id,
        start_id=start_id,
        end_id=end_id,
        segments=stored_segments,
        classification_result=route_selection["evaluation"],
    )
    return jsonify(
        id=route_id,
        saved_segments=len(validated_segments),
        sectors=route_save_result["sectors"],
        downloaded_images=route_save_result["downloaded_images"],
        missing_images=route_save_result["missing_images"],
        classification_output=route_save_result["classification_output"],
        cnn_average=route_save_result["cnn_average"],
        route_comparisons=route_save_result["comparisons"],
        selected_route_index=route_save_result["selected_route_index"],
        selected_route=route_data,
    ), 201 #return the ID of the newly created saved route and the number of saved segments


if __name__ == "__main__":
    # Port 5000 by default; set PORT to change it (e.g. PORT=5001 on a Mac, where AirPlay Receiver uses 5000).
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=True)
