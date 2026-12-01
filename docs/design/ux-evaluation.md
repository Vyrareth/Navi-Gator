# Navi-Gator trip planner page (Plan Trip and Save Route) - Made with Intent, /evaluate Skill

## Anti-Pattern Verdict
Minor Issues: the route the CNN "selects" is presented with more certainty than the ratings behind it support.

## Priority Issues

### Critical

**The app's main feature is hidden behind a button called "Save route"**
- **What happens:** Rating roads by condition and choosing the best of the three routes only happens when the user clicks "Save route", a small button that appears below the segment JSON after Plan Trip. Nothing on the page says that this button is what finds the road-condition route.
- **Why it matters:** A driver who wants the smoothest route reads "Save" as "bookmark this", stops after Plan Trip, and only ever sees the fastest routes, which is what any map app already gives them; in the class demo the product's whole point stays invisible unless the presenter knows to click it.
- **Breaks:** match between system and real world; recognition rather than recall.
- **Change:** Present road-condition rating as its own clearly named primary action next to the route results, and keep saving as a separate, secondary outcome.

**After Plan Trip, the routes are drawn where nobody can see them**
- **What happens:** The map sits below the "Route Segments (JSON)" box, which fills with hundreds of lines of raw JSON after Plan Trip, so on a laptop or projector the map and its route lines are entirely off-screen and the first thing in view is code.
- **Why it matters:** The user's reward for planning a trip (seeing their routes) requires scrolling past developer output they cannot read, and in a live demo the audience sees JSON instead of the map.
- **Breaks:** visibility of system status; aesthetic and minimalist design.
- **Change:** Make the map the dominant, always-visible area of the screen and keep the trip inputs and results beside it.

### Major

**Developer data is shown to drivers**
- **What happens:** The page shows a "Route Segments (JSON)" box with keys like "Start LatLon", and the Save result lists lines such as "CC_6C_Haddon_Avenue: avg 3.5/5 (worst 3, best 4, 105 segments)", plus sector codes like "CC_4B, CC_5B, …".
- **Why it matters:** Drivers do not know what a sector, a segment or JSON is, so the information that should build trust in the route reads as noise and pushes the useful parts out of view.
- **Breaks:** match between system and real world; aesthetic and minimalist design.
- **Change:** Remove the raw JSON and sector codes from the driver's view and express results in road names, plain ratings and travel time, keeping the technical detail behind an optional view for the team.

**The three routes can't be compared at a glance**
- **What happens:** Routes are listed as text lines ("Route 2 (purple): 5.5 km, about 11 minutes"), told apart only by a color name, and the only way to inspect one is to click its thin line on the map, which nothing tells the user they can do; overlapping detour routes are hard to see.
- **Why it matters:** Choosing between routes is the decision the page exists for, and a user who can't connect a text line to a map line, or who can't tell colors apart, can't make it.
- **Breaks:** recognition rather than recall; visibility of system status.
- **Change:** Present each route as a selectable item that pairs its color, time, distance and (after rating) condition, and keeps the list and the map line in sync both ways.

**Rating takes about a minute with almost no feedback**
- **What happens:** After clicking "Save route" the only feedback is the text "Saving route..." for 40 to 80 seconds while images download and the CNN runs; there is no progress, no sense of how long it will take, and no way to cancel.
- **Why it matters:** A driver, or a presenter in front of a class, can't tell a slow rating from a frozen page and is likely to click again or reload.
- **Breaks:** visibility of system status; user control and freedom.
- **Change:** Show staged progress through the rating (finding roads, downloading images, rating, choosing) with a time expectation, and let the user cancel.

**The chosen route looks more certain than it is**
- **What happens:** The result marks one route "(selected)" and says "The highest CNN average was selected" even when the averages differ by 0.03 (3.47 vs 3.50) and the winner is 7 minutes slower; it does not say when only part of a route had images to rate.
- **Why it matters:** Drivers trust the pick and accept a longer drive for a difference that is noise, and they are never told when the rating covered only a fraction of the route.
- **Breaks:** opacity about AI decision-making; help users recognize, diagnose, and recover from errors.
- **Change:** State the pick's margin, its time cost and how much of each route was rated, and say plainly when routes are effectively tied.

**After rating, the other routes disappear**
- **What happens:** When rating finishes, all route lines are removed and only the selected route is redrawn in green; the comparison exists only as text.
- **Why it matters:** The user loses the ability to see what they were choosing between, or to pick a different route if they prefer the faster one.
- **Breaks:** user control and freedom; visibility of system status.
- **Change:** Keep all rated routes visible and selectable, with the recommended one emphasized rather than the others removed.

**Error messages speak in system terms**
- **What happens:** Failures surface raw system text, such as "R2 image downloads are not configured: Set the R2 environment variables before downloading images: CLOUDFLARE_R2_ACCESS_KEY_ID…" or "Route lookup failed: <urlopen error …>".
- **Why it matters:** A driver can't act on environment variables or network errors, so the message gives no path to recovery.
- **Breaks:** help users recognize, diagnose, and recover from errors.
- **Change:** Show a plain-language message that says what failed and what the user can do, and log the technical detail for the team.

### Minor

**Start and destination aren't marked on the map**
- **What happens:** All 40 saved locations show as identical blue pins, and the trip's start and destination look the same as every other pin.
- **Why it matters:** Users can't confirm at a glance that the app understood where they are going, especially after typing an address.
- **Breaks:** visibility of system status.
- **Change:** Give the trip's start and destination distinct, labeled markers and quiet the unrelated saved-location pins while a trip is shown.

**Pressing Enter does nothing**
- **What happens:** The start and destination fields aren't part of a form, so pressing Enter after typing an address doesn't plan the trip.
- **Why it matters:** Keyboard users and anyone typing quickly expect Enter to submit and think the page is unresponsive.
- **Breaks:** flexibility and efficiency of use; consistency and standards.
- **Change:** Let Enter in either field plan the trip.

**The saved-locations list repeats the map with raw coordinates**
- **What happens:** "Available Locations" at the bottom lists all 40 places with coordinates like "(39.8837, -75.0682)", duplicating the suggestions and map pins.
- **Why it matters:** It adds length and noise without helping any task.
- **Breaks:** aesthetic and minimalist design.
- **Change:** Remove the list from the main view; the field suggestions and map already cover it.

### Cosmetic

**The page has no visual design yet**
- **What happens:** The page uses the browser's default serif font, default buttons and inputs, and headings close in size to body text, and greets with "Welcome to Navi-Gator!".
- **Why it matters:** It reads as unfinished on a projector and gives no visual hierarchy to guide the eye to the map and the decision.
- **Breaks:** aesthetic and minimalist design.
- **Change:** Apply a consistent visual system with a clear type scale, readable-at-distance sizes and an identity for the product.

## Positive Findings
- Typed addresses and saved locations share one field with live suggestions, so users don't have to choose a mode first.
- Plan Trip disables its button and says what it's doing, and returns in about 2 to 4 seconds.
- Input mistakes are caught early with clear messages ("Please choose two different locations.", "Couldn't find '…' in the Camden County area. Try adding the town").
- Results are announced to screen readers (live regions) and the fields use proper combobox roles.
- Offering three candidate routes, not one, is the right foundation for a choice-based product.
