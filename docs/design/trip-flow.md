# Navi-Gator trip flow (Made with Intent /journey skill)

## Problem Statement
A driver in Camden County wants to get from one place to another on roads in good condition, and to know what that costs in time. The flow starts when they open the page and ends when they have chosen a route, with its road condition and travel time, and the trip is recorded. Today's page hides the road-condition rating behind a button called "Save route", buries the routes below raw JSON, removes the alternatives once rating finishes and presents the pick with more certainty than the ratings support (evaluation-navigator-trip-planner.md, Critical and Major findings).

The whole flow is one page: a map that fills the screen and a side panel whose content changes with the step. No step navigates away.

## User Context & Variations

| Who or what | What changes |
|---|---|
| Presenter in a class demo, on a projector | The empty panel offers two or three example trips that fill both fields in one click, so the demo never depends on typing an address live. Everything else is the same flow. |
| Driver who picks a saved location | The field resolves instantly from the suggestion list; no address lookup, so no "not found" branch. |
| Driver who types an address | The address is looked up when they ask for routes; if it isn't found in the Camden County area, the flow stops at the field with the reason, and nothing else is lost. |
| Trip where only one or two distinct routes exist | The panel shows the routes that exist and says there are no other distinct routes; rating still compares whatever is there. |
| Trip outside the photographed sectors | Rating returns no score for a route without road photos; that route says so on its card and is left out of the recommendation instead of scoring zero. |
| Small screens (phones) | Out of scope for this version; the panel stacks below the map and the flow is unchanged. |

## Screen-by-Screen Flow

### 1. Ready
Exists so the first thing anyone sees is the map of the county and the one question the product asks: from where, to where. The panel holds the two fields and the "Find routes" action, plus the example trips. Choosing a suggestion, typing an address, or clicking an example trip moves the person on; pressing Enter in either field is the same as "Find routes". Identical start and destination are stopped here with a message at the fields.

### 2. Finding routes
Exists because the routing service takes two to four seconds and the person needs to know it's working. The panel keeps the fields visible and shows that routes are being found; the map does not change yet. If an address isn't found, the flow returns to Ready with the message at the field that failed and the other field kept. If the routing service fails, the flow returns to Ready with a message and the same inputs, ready to try again.

### 3. Compare routes
Exists because the product's value is a choice between routes, and the choice has to be legible before any rating. The map shows every route at once, with the start and destination marked distinctly from the saved-location pins, and fits the view to the trip. The panel shows one card per route, named by its main road ("via Marlton Pike"), with its time and distance and the same color as its line; the fastest is selected first. Selecting a card highlights its line and selecting a line selects its card. A driver who only cares about time can stop here; the selected route is their route. The primary action is "Rate road conditions", which rates all routes at once and says up front that it takes about a minute. Editing either field marks the routes as out of date until the person finds routes again.

### 4. Rating road conditions
Exists because rating downloads road photos and runs the model for 40 to 80 seconds, long enough that silence reads as a frozen page. The routes stay on the map and the cards stay selectable while the panel shows that rating is in progress, the time elapsed against "usually about a minute", and what rating does (finding the roads on each route, getting their photos, rating each stretch, comparing the routes). The person can stop waiting, which returns them to Compare routes with nothing lost. If rating fails, the flow returns to Compare routes with a plain message and the option to try again; the routes are never removed.

### 5. Rated routes
Exists to answer the question the person came with, honestly. Every route stays on the map and in the panel; each card now adds its road-condition score out of 5, and a "Fastest" or "Smoothest roads" label where it applies. When the best score leads by a clear margin, that route is recommended and selected, with what it costs ("4 min longer than the fastest"). When the scores are within the tie margin, the panel says the roads are about the same on every route and recommends the fastest. A route with no road photos says so and is not recommended. Each card can open its road-by-road detail, in road names and scores only. The rated trip is recorded automatically, and the panel says so in a short line; there is no separate save step. "Plan another trip" returns to Ready with the fields cleared and the map reset.

## Interaction Specifications

| Moment | Change | Timing |
|---|---|---|
| Hover a route card or line | Its line thickens and comes to the front; the other lines fade to about half strength | 150 ms |
| Select a route card or line | Selection moves to that route and stays until another is selected | Immediate |
| Find routes completes | Lines draw onto the map, the view fits the trip, cards appear in order of travel time | 300 ms |
| Field edited after routes exist | Cards and lines dim and an "out of date" note appears; rating is unavailable until routes are found again | Immediate |
| Rating starts | The rate action is replaced by the progress view; elapsed time counts up | Updates every 1 s |
| Stop waiting | Progress view closes and Compare routes returns as it was; the request is abandoned | Immediate |
| Rating completes | Scores and labels appear on the cards; the recommended route is selected and its line emphasized | 200 ms fade |
| Plan another trip | Panel returns to Ready, routes and markers are removed, map returns to the county view | 300 ms |
| Reduced-motion preference | All transitions above happen without animation | None |

## Open Questions
- What score gap counts as a tie between routes: 0.2, or something else?
- When routes tie, should the recommendation be the fastest route, or no recommendation at all?
- Should example trips stay visible in the panel after the first trip, or only on the empty screen?
