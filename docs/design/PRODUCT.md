# Product, Made with Impeccable. 

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
Drivers in Camden County, New Jersey, who want to get from one place to another on roads in good condition and want to know what that costs in travel time. They plan a trip before driving, on a laptop or desktop browser; the page is not used while driving.

## Product Purpose
Navi-Gator plans driving routes that account for road surface condition, not just distance and time. For a trip it finds up to three candidate routes, rates the roads along each one from road photos with a trained model, and recommends a route, showing which roads are rough so the driver is never blindsided. Success: a driver can see their options, understand the condition of each, and choose with confidence in a few minutes.

## Positioning
Mainstream navigation (Google Maps, Waze) optimizes for time and distance and will route a driver down a pothole-ridden road without warning. Navi-Gator treats road quality as a first-class routing factor, rated by a CNN from imagery of the actual roads in Camden County.

## Operating Context
- One page: a map with a side panel. Trip states: Ready, Finding routes (2–4 s), Compare routes, Rating road conditions (a few minutes; about 3.5 min for Camden → Cherry Hill with 164 sectors), Rated routes; plus address-not-found.
- Start and destination are either one of 40 saved Camden County places or a typed address (looked up only within the Camden County area).
- Routes come from the public OSRM routing service; road photos are stored in Cloudflare R2 and organized by map sector (164 sectors as of Nov 26, 2026).
- Rating downloads the photos for the roads on each route, rates each stretch 1–5 with the CNN, averages per route, and records the trip.
- Built as a Rutgers software engineering class project; it is demonstrated live, but the design serves drivers, not the demo.

## Capabilities and Constraints
- Stack: Flask (Python) serving one Jinja HTML template with inline CSS and JavaScript; Leaflet map with OpenStreetMap tiles. No front-end framework or build step.
- Rating scale: 5 = Excellent (route freely) … 1 = Do-Not-Travel (avoid).
- The CNN's ratings currently cluster at 3–4 and routes often score within a few hundredths of each other; the team has accepted model accuracy as a future improvement. The interface must present close scores honestly (tie margin assumed 0.2, tie recommends the fastest route; to be confirmed).
- Coverage is partial: parts of many routes have no road photos yet. The current backend does not report how much of a route was rated.
- The backend does not report rating progress stages; only elapsed time is known.
- Decided (revised Nov 26, 2026): routes on the map are solid, thick lines in each route's own color, the selected one on top with a light outline; the earlier dot trail was dropped because it was hard to see. Road condition is shown in the route cards and in a road-by-road list for the selected route.
- Decided (Nov 26, 2026): the map keeps the standard light OpenStreetMap tiles. A dark map (Stadia Alidade Smooth Dark) was compared and declined.

## Brand Commitments
- Name: Navi-Gator (with hyphen). The gator pun is part of the identity and should show up in it.
- Visual direction chosen by the product owner (Nov 26, 2026): minimal dark green with off-white to contrast it, playing into the gator name. Swamp green (#1f3a2a), warm off-white, juvenile-alligator crossband cream as the accent; Big Shoulders for the wordmark and headings, Overpass for text. The team deck ("Navi-Gator SWE project": black, Urbanist, lime) was considered and set aside; it is not a commitment.

## Evidence on Hand
- Real trip data from testing, e.g. Camden → Cherry Hill: three routes of 12, 13 and 19 minutes scoring 3.47, 3.44 and 3.50.
- Saved places: 40 Camden County towns and landmarks in test_navigation.db.
- No user research, testimonials, usage numbers or press exist; none may be invented.

## Product Principles
1. Show road condition as part of the choice, never hidden behind a secondary action.
2. Be honest about uncertainty: say when routes are effectively tied and when a route was only partly rated.
3. Keep every option visible; recommend, never remove.
4. Speak in road names, minutes and plain ratings, never in system terms (sectors, segments, JSON).

## Accessibility & Inclusion
WCAG 2.2 AA: text and controls meet contrast minimums, everything works by keyboard, results are announced to screen readers, and route identity never relies on color alone.
