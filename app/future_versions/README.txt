Navi-Gator: future version of Save Route (not used by the app right now)
=========================================================================

"route_rating_location_matching.py" is a drop-in replacement for "route_rating.py". It was built and tested on Nov 25, 2026, then set aside so the demo uses
the original version.

What it changes
  1. Location-based road matching. The original matches a route's roads to sectors by NAME only,
     so e.g. "Haddon Avenue" pulls in every sector in the county that has a Haddon Avenue.
     This version converts the route's path into NJ State Plane feet (the same system as the
     sector corners in the database) and only rates a road inside the sectors the route drives through.
  2. Image cache. Downloaded R2 screenshots are kept in image_cache/ so repeat saves skip the download.

Measured on Camden -> Cherry Hill (3 candidate routes, 79-sector database)
                       original      this version
  Sectors              32            9
  Images rated         5,382         2,957
  Route picked         19 min        12 min
  Repeat save          same          ~41 s (78 s first time)

Known trade-off: the image cache is large (~1.2 GB per trip area; images are ~400 KB each).
A next step would be caching the CNN's per-road ratings instead of the images.

To try it: copy this file over "route_rating.py" (keep that name) and restart the app.
