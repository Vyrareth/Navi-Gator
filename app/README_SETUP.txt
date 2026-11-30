Navi-Gator - setup
==================

QUICK START (one command)  <- use this; the manual steps below are the fallback
--------------------------------------------------------------------
Needs Python 3.12 (python.org). From this app/ folder:

  Mac:      python3 run.py
  Windows:  py run.py

First run creates .venv and installs everything (a minute or two), then the app opens in
your browser on the first free port from 5000 (5001 on most Macs). Ctrl+C stops it.

To rate road conditions (CNN), set up the CNN environment once:
  Mac:      python3 run.py --setup-cnn
  Windows:  py run.py --setup-cnn
and paste your R2 keys into r2_keys.sh (created on first run; never commit it).

Options:  --port 5050   use a specific port
          --no-browser  don't open the browser

FOLDER LAYOUT (keep these names - the code looks them up by name)
  app/
    run.py                              <- one-command start (this is what you run)
    navigator_app.py                    <- the Flask web app (routes, address lookup, API)
    route_rating.py                     <- picks sectors/roads, downloads photos from R2, runs the CNN
    road_classifier.py                  <- loads the CNN and rates road photos 1-5
    road_cnn.keras                      <- the trained CNN model
    naviGator_camcountyUpdated_db.db    <- sectors / roads / photo locations (164 sectors)
    test_navigation.db                  <- 40 saved Camden County places + saved trips
    templates/index.html                <- the page (HTML + CSS + JS)
    static/fonts/                       <- Big Shoulders Display + Overpass (self-hosted)
    requirements-app.txt                <- Flask, geopy
    requirements-r2.txt                 <- boto3
    requirements-road-classifier.txt    <- tensorflow, numpy, pillow
    future_versions/                    <- faster location-based rating, not used by default
  Created on your machine and never committed: .venv/, .venv-classifier/, r2_keys.sh,
  Route_storage.json (saved trip details).

--------------------------------------------------------------------
MANUAL SETUP (if run.py can't be used)
--------------------------------------------------------------------
Mac (Terminal), from app/:
  python3 -m venv .venv
  ./.venv/bin/pip install -r requirements-app.txt -r requirements-r2.txt
  python3.12 -m venv .venv-classifier
  ./.venv-classifier/bin/pip install -r requirements-road-classifier.txt
  export CLOUDFLARE_R2_ACCESS_KEY_ID="<your key>"
  export CLOUDFLARE_R2_SECRET_ACCESS_KEY="<your secret>"
  PORT=5001 ./.venv/bin/python navigator_app.py

Windows (PowerShell), from app\:
  py -3.12 -m venv .venv
  .\.venv\Scripts\pip install -r requirements-app.txt -r requirements-r2.txt
  py -3.12 -m venv .venv-classifier
  .\.venv-classifier\Scripts\pip install -r requirements-road-classifier.txt
  $env:CLOUDFLARE_R2_ACCESS_KEY_ID = "<your key>"
  $env:CLOUDFLARE_R2_SECRET_ACCESS_KEY = "<your secret>"
  .\.venv\Scripts\python navigator_app.py

Then open http://127.0.0.1:5000 (Mac: 5001 if you set PORT=5001; AirPlay Receiver uses 5000).
The CNN environment MUST be Python 3.12 (TensorFlow has no build for newer versions).
Keys belong in the terminal or r2_keys.sh only - never paste them into source files.
