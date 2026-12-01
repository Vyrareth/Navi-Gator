---
name: Navi-Gator
description: Camden County trip planner that shows road condition next to travel time and distance.
colors:
  swamp-shell: "#1f3a2a"
  swamp-shell-hover: "#2b4c37"
  on-shell: "#f4f1e6"
  on-shell-muted: "#c4cfbf"
  crossband-cream: "#e6cb80"
  ground: "#f4f1e6"
  card: "#fbf9f2"
  card-tint: "#ebe6d4"
  paper: "#ffffff"
  ink: "#17211a"
  ink-muted: "#48574c"
  line: "#d6cfb8"
  line-strong: "#a9a28a"
  error: "#a3261b"
  error-tint: "#f7e4df"
  route-1: "#1f6b43"
  route-2: "#2f5d9e"
  route-3: "#9a5b12"
typography:
  wordmark:
    fontFamily: "Big Shoulders Display, Arial Narrow, sans-serif"
    fontSize: "1.875rem"
    fontWeight: 800
    lineHeight: 1
    letterSpacing: "0.02em"
  display:
    fontFamily: "Big Shoulders Display, Arial Narrow, sans-serif"
    fontSize: "2.25rem"
    fontWeight: 800
    lineHeight: 1.05
    letterSpacing: "0.01em"
  headline:
    fontFamily: "Big Shoulders Display, Arial Narrow, sans-serif"
    fontSize: "1.75rem"
    fontWeight: 800
    lineHeight: 1.05
    letterSpacing: "0.01em"
  figure:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "1.625rem"
    fontWeight: 800
    lineHeight: 1.1
    letterSpacing: "-0.01em"
    fontFeature: "tnum"
  title:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 700
    lineHeight: 1.3
  body:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 700
  caption:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 400
rounded:
  plate: "3px"
  item: "6px"
  field: "10px"
  card: "12px"
  pill: "999px"
spacing:
  xs: "6px"
  sm: "10px"
  md: "14px"
  gap: "18px"
  lg: "24px"
  xl: "32px"
components:
  button-primary:
    backgroundColor: "{colors.swamp-shell}"
    textColor: "{colors.on-shell}"
    typography: "{typography.title}"
    rounded: "{rounded.card}"
    padding: "0 20px"
    height: "56px"
  button-primary-hover:
    backgroundColor: "{colors.swamp-shell-hover}"
  button-secondary:
    backgroundColor: "transparent"
    textColor: "{colors.swamp-shell}"
    rounded: "{rounded.card}"
    padding: "0 20px"
    height: "48px"
  button-secondary-hover:
    backgroundColor: "{colors.card-tint}"
  input-text:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.field}"
    padding: "0 14px"
    height: "48px"
  route-card:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "14px 14px 14px 12px"
  route-card-selected:
    backgroundColor: "{colors.paper}"
    padding: "13px 13px 13px 11px"
  tag:
    backgroundColor: "{colors.card-tint}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: "2px 10px"
  tag-recommended:
    backgroundColor: "{colors.crossband-cream}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: "2px 10px"
  app-bar:
    backgroundColor: "{colors.swamp-shell}"
    textColor: "{colors.on-shell}"
    padding: "12px 24px"
  scute:
    backgroundColor: "{colors.swamp-shell}"
    rounded: "{rounded.plate}"
    width: "12px"
    height: "8px"
---

# Design System: Navi-Gator, Made with Impeccable. 

## Overview

Navi-Gator is a single-page web app. A dark green bar runs across the top. Below it, a side panel on the left
holds the trip form, route cards and results, and a map fills the rest of the screen.

The color scheme is dark green and off-white, with one cream accent and a separate color for each route.
The logo is a small gator icon next to the name.

The values at the top of this file are the exact colors, fonts, sizes and spacing used in
`app/templates/index.html`.

## Colors

### Primary
- **Dark green** (#1f3a2a, hover #2b4c37): top bar, main buttons, selected route card border, links,
  icons, filled road-length markers.

### Secondary
- **Cream** (#e6cb80): the GATOR half of the logo, the Recommended tag, the strip under the top bar,
  the highlight on a route card whose score just changed, and the highlighted road on the map.

### Tertiary
- **Route colors**: route 1 green (#1f6b43), route 2 blue (#2f5d9e), route 3 brown (#9a5b12). Each color is
  used for that route's map line and card swatch only.

### Neutral
- **Off-white** (#f4f1e6): panel background and text on the green bar.
- **Light green-grey** (#c4cfbf): secondary text on the green bar.
- **Light card** (#fbf9f2): route cards, message boxes, map buttons.
- **Card tint** (#ebe6d4): tags, hover fills, disabled inputs, loading placeholders.
- **White** (#ffffff): inputs, the address suggestions list, the selected route card, the rating progress box.
- **Dark text** (#17211a): main text and the keyboard focus outline.
- **Muted text** (#48574c): secondary text such as times, distances and hints.
- **Lines** (#d6cfb8 light, #a9a28a dark): borders and dividers; the darker one for inputs and empty markers.
- **Error** (#a3261b on #f7e4df): error messages and invalid fields only.

## Typography

**Headings:** Big Shoulders Display, bold, uppercase. Used only for the logo and headings.
**Everything else:** Overpass.
Both fonts are stored in `app/static/fonts/`. Times, distances, scores and the timer use same-width digits
so numbers line up.

### Hierarchy
- **Logo** (Big Shoulders 800, 1.875rem): NAVI-GATOR in the top bar.
- **Panel heading** (Big Shoulders 800, 2.25rem): Plan a trip.
- **Section heading** (Big Shoulders 800, 1.75rem): Routes, and the result heading after rating.
- **Route score** (Overpass 800, 1.625rem): the score on each route card.
- **Route name** (Overpass 700, 1.0625rem): route names, the trip line, large button text.
- **Body** (Overpass 400, 1rem): regular text.
- **Labels** (Overpass 700, 0.9375rem): form field labels.
- **Small text** (Overpass 400, 0.8125rem): small labels, the score scale, tags.

## Layout

- Top bar with 12px by 24px padding, followed by a 6px cream and green strip.
- A 420px side panel on the left and the map on the right. The panel scrolls; the map stays in place.
- The panel has 24px padding and 18px between sections. Route cards are 10px apart. Form fields are 14px
  apart, with 6px between a label and its field.
- Route cards have three columns: color swatch, route name with time and distance, and the score.
- At 900px wide or less, the panel moves above the map and the map takes 60% of the screen height.

## Elevation & Depth

Cards, buttons and message boxes are flat, separated by background color and 1px borders.
Only elements that sit on top of other content have a shadow.

### Shadow Vocabulary
- **Address suggestions list:** `0 12px 24px -12px rgba(23,33,26,.35)`
- **Map zoom buttons:** `0 2px 6px rgba(23,33,26,.15)`
- **Updated route card:** a 4px cream outline `0 0 0 4px #e6cb80`, shown for 2.4 seconds.

## Shapes

- Corners: 12px for cards, buttons and message boxes; 10px for inputs, the suggestions list and map buttons;
  6px for list rows; 3px for route swatches and road-length markers; fully rounded for tags.
- Borders are 1px. Selected, loading and error states use a 2px border (dark green, or red for errors),
  with 1px less padding so the size stays the same.
- The strip under the top bar is made of cream bars of uneven width on dark green.

## Components

### Buttons
- At least 48px tall (56px for the large ones), 12px corners, full width in the panel.
- **Main:** dark green with off-white text. Used for Find routes and Rate road conditions. Hover darkens it.
  While working, it shows a spinner.
- **Secondary:** dark green outline and text on a clear background. Used for Stop waiting and
  Plan another trip.
- **Text link:** underlined dark green text, used for Change.
- Every button shows a 3px dark outline when reached with the keyboard.

### Chips
- Small rounded tags on route cards. Recommended is cream. Fastest and Smoothest roads use the card tint.

### Cards / Containers
- **Route card:** color swatch, route name (via the main road), time and distance, and the road score with
  the 1 to 5 scale under it. Hover darkens the border. The selected card is white with a 2px dark green border.
- **Message box:** light card background, an icon, a bold title and text. The error version is red.
  The rating progress version shows a spinner, a running timer and the four rating steps.
- **Loading placeholder:** card-shaped blocks that shimmer while routes load.

### Inputs / Fields
- 48px tall, white, 10px corners, label above.
- Hover darkens the border. Keyboard focus shows a 3px dark outline.
- An invalid field gets a 2px red border with a red message under it.
- Address suggestions appear in a list under the field while typing.

### Navigation
- Top bar: gator logo and NAVI-GATOR on the left, Camden County road conditions on the right,
  then the cream strip.

### Road-by-Road List
- Shows the selected route's roads in driving order, along a 4px dark green line on the left.
- Each row: road name, its length, its rating (for example 4.0 good) or No photos yet, and a row of small
  markers for the road's length (3 per km, from 1 to 14).
- Filled markers mean the road was rated. Empty outlines mean there are no photos for it.
- Hovering or focusing a row highlights that road on the map.

### Map
- Standard light OpenStreetMap tiles.
- Routes are solid lines, offset slightly so overlapping routes show side by side. Other routes are 6px wide;
  the selected route is 8px wide and drawn on top.
- Start and end are white circles with labels. Saved places are small cream dots that fade once a trip
  is planned.
- The Show rated area option shades the part of the county that has road photos.

## Do's and Don'ts

### Do:
- **Do** use dark green for the top bar and main buttons, and off-white for the panel.
- **Do** keep each route's color the same on its map line and its card, and always show the route's name.
- **Do** use Big Shoulders only for the logo and headings.
- **Do** use a 2px border to show selected, loading and error states.
- **Do** show the 3px keyboard focus outline on everything clickable.

### Don't:
- **Don't** use pure black text or plain grey backgrounds.
- **Don't** use cream for large backgrounds.
- **Don't** use route colors for anything other than routes.
- **Don't** add shadows to cards, buttons or message boxes.
- **Don't** switch to a dark map. A dark map was tried and not used.
- **Don't** draw routes as dotted lines. They were tried and were too hard to see.
