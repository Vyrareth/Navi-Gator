# Navi-Gator

**A Camden County, NJ trip planner that rates the road condition along every route, not just its distance and time.**

Mainstream navigation apps optimize for time and distance, and will happily send you down a pothole-ridden road
without warning. Navi-Gator finds up to three routes for a trip, rates the roads along each one from aerial
road photos with a convolutional neural network (CNN), and recommends a route, showing which roads are rough so
you're never blindsided.

*Rutgers University, Software Engineering (Fall 2026). Built by 5 CS students.*

![Navi-Gator rating three routes from Audubon to Cherry Hill Mall: route cards with time and distance, rating progress, and the routes drawn on the map](docs/images/Web_interface.png)

## Architecture

How a trip goes from two places to a rated, recommended route:

```
 From / To (saved place or address, limited to the Camden County area)
        │
        ▼
 OSRM routing service ──► up to 3 candidate routes (alternatives + detour routes)
        │
        ▼
 Sector database (SQLite, 164 map sectors) ──► which sectors, roads and road photos each route uses
        │
        ▼
 Cloudflare R2 ──► download those road photos
        │
        ▼
 CNN (TensorFlow/Keras) ──► 1-5 rating per road stretch ──► average per route
        │
        ▼
 Recommendation (tie margin 0.2) ──► map, route cards, road-by-road strip
```

The road photos come from NJGIN aerial imagery: the county is split into a grid of map sectors, the roads in each
sector are found and sampled at regular intervals, and each sample is saved as an image and uploaded to R2
(`backend/naviGator_db/`). The CNN was trained on labeled road images (`backend/CNN/`).

## Project hierarchy

How the pieces of the project fit together. The Product Owner's paperwork guides the build, `navigator_app.py`
runs the app and calls each subsystem, and the data pipeline in `backend/` produces the road photos and the CNN
the app relies on.

```mermaid
flowchart TD
    subgraph PO["Paperwork (Product Owner)"]
        PID["PID / Definition of Done"]
        REQ["Requirements"]
        BACK["Product backlog / sprint retrospectives"]
    end

    RUN["run.py<br/>(one-command start)"]
    MAIN["navigator_app.py<br/>(Flask app, orchestrator)"]
    FE["Front end<br/>templates/index.html<br/>(Leaflet + OpenStreetMap)"]

    subgraph SUB["Core subsystems"]
        LOC["Address lookup<br/>(Nominatim, Photon)"]
        ROUTE["Routing<br/>(OSRM, up to 3 routes)"]
        RATE["route_rating.py<br/>(route to sectors, roads, photos)"]
        DB["SQLite databases<br/>(164 sectors, saved places, trips)"]
        R2["Road photos<br/>(Cloudflare R2)"]
        CNN["road_classifier.py<br/>(CNN rating, 1 to 5)"]
    end

    subgraph PIPE["Data pipeline (backend/)"]
        SECT["Sector processing"]
        ROADS["Road finding"]
        SHOT["Auto-screenshots<br/>(NJGIN aerial imagery)"]
        UP["R2 upload"]
        TRAIN["CNN training"]
    end

    PO -. guides .-> MAIN
    RUN --> MAIN
    MAIN --> FE
    MAIN --> LOC
    MAIN --> ROUTE
    MAIN --> RATE
    RATE --> DB
    RATE --> R2
    RATE --> CNN
    SECT --> DB
    SECT --> ROADS --> SHOT --> UP --> R2
    TRAIN --> CNN
```

The team's original hand-drawn hierarchy from Sprint 0 (the first plan, before the design changed) is in
[`docs/project-hierarchy.md`](docs/project-hierarchy.md).

## What it does

- **Plan a trip** between any two places in Camden County: pick one of 40 saved places, or type an address
  (with suggestions as you type).
- **Compare up to three routes**, each named by its main road, with time and distance, drawn side by side on the map.
- **Rate road conditions:** downloads the road photos along every route and rates each stretch from
  **1 (do not travel) to 5 (excellent)** with the CNN.
- **An honest recommendation:** when routes score within 0.2 of each other, Navi-Gator says they're about the same
  and recommends the fastest, instead of sending you the long way for a difference that is noise.
- **Road by road:** the selected route's roads in driving order, each with its rating; hover one to find it on the map.
- **Coverage you can see:** the part of the county with road photos is shaded on the map.
- **Recent trips:** replan a rated trip in one click.

## Quick start

**Just want to try it?** Download **[Navi-Gator.zip](Navi-Gator.zip?raw=true)** (top of this repo), unzip it,
and follow `HOW TO RUN.txt` inside. It walks through installing Python, starting the app, and stopping it, on Mac and Windows.

**From the repo:** needs **Python 3.12**
([3.12.10](https://www.python.org/downloads/release/python-31210/), the last 3.12 with an installer).
From the `app/` folder:

```bash
python3 run.py          # Mac
py run.py               # Windows
```

The first run installs everything into a local `.venv`, then opens the app in your browser
(on the first free port from 5000). Press **Ctrl+C** to stop.

To use **Rate road conditions**, set up the CNN environment once and add R2 keys:

```bash
python3 run.py --setup-cnn          # Windows: py run.py --setup-cnn
```

then paste the team's Cloudflare R2 keys into `app/r2_keys.sh` (created on first run, ignored by git).
Without keys, everything except rating works. More detail: [`app/HOW TO RUN.txt`](app/HOW%20TO%20RUN.txt) (step by step)
and [`app/README_SETUP.txt`](app/README_SETUP.txt) (folder layout, manual setup).

## Repository layout

```
app/          The application: run.py, HOW TO RUN.txt, navigator_app.py (Flask), route_rating.py (sectors → R2 → CNN),
              road_classifier.py + road_cnn.keras (the CNN), templates/, static/, the databases
backend/      Data pipeline: sector processing, road finding, auto-screenshots, R2 upload, CNN training
research/     Road-condition rating research (rubric, features, notebook)
docs/         Project documents (planning, sprints, design) and screenshots
prototypes/   Early experiments, kept for the record
Navi-Gator.zip   The download: the app, run.py and HOW TO RUN.txt (rebuild with make_release.py)
```

## Current limitations

- **Coverage:** road photos exist for 164 of the county's 299 map sectors (about half, mostly the north and west).
  Roads elsewhere show "No photos yet".
- **CNN accuracy:** the model rates most roads 3-4, so routes are often close; accuracy improvements are planned
  (Version 2.0, after road isolation).
- **Rating speed:** rating a trip takes a few minutes, because every candidate route's photos are downloaded and rated.
- **Online services:** routing (OSRM), address lookup (Nominatim, Photon), map tiles (OpenStreetMap) and photos
  (Cloudflare R2) all need an internet connection.

## Future work

More sectors and neighboring counties · a retrained CNN with road isolation · faster rating by matching roads by
location and caching ratings · a hosted version · a phone layout.

## Team

| Role | Name |
|---|---|
| Product Owner | Vyrareth Kuch |
| Scrum Masters | Edgar (front end), Don Frenzel (back end) |
| Developers | Vyrareth Kuch, Don Frenzel, Edgar, Nitin Charles, Cristofer |

**Built with:** Python, Flask, SQLite, Leaflet + OpenStreetMap, OSRM, geopy/Nominatim, Photon, Cloudflare R2 (boto3),
TensorFlow/Keras.
