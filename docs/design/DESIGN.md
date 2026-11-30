---
name: Navi-Gator
description: Camden County trip planner that weighs road condition alongside time, kept like a road-trip strip map on swamp green.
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

# Design System: Navi-Gator

## Overview

**Creative North Star: "The Gator's Strip Map"**

Navi-Gator reads like a road-trip strip map kept by a gator. A swamp-green shell holds a warm off-white panel beside a plain, light OpenStreetMap; the decision (which route, what it costs in minutes, how rough its roads are) leads, set in condensed highway-sign capitals and a highway-sign text face. The gator lives in the materials rather than in illustration: the crossband cream of a juvenile alligator marks the wordmark, the recommended route and a broken stripe under the app bar, and the road-condition glyph is a run of scutes, the small rounded plates of a gator's back.

The density is that of a working tool: one 420px panel, cards with hairline borders, figures in tabular numerals, everything legible at a glance on a laptop. The map is deliberately quiet so the route lines, each in its own fixed colour, carry the meaning; the selected route is the one reserved emphasis, drawn thicker and cased in off-white on top.

Off-white is never neutral grey and ink is never pure black: every neutral leans warm (ground, card, lines) or green (ink, muted ink). The system refuses the category default of a grey sidebar with a blue line on a map.

**Key Characteristics:**
- Swamp-green shell for the app bar and primary actions; warm off-white ground for the panel.
- Crossband cream used sparingly: wordmark accent, Recommended tag, crossband strip, just-rated glow, selection, hovered-road highlight.
- Big Shoulders Display, uppercase, for the wordmark and headings only; Overpass for everything else.
- Tabular numerals for every time, distance, score and elapsed clock.
- Three fixed route colours drawn as solid thick offset lanes; route identity always also carried by the card's road name.
- Scute tiles as the road-by-road length glyph.

## Colors

A two-pole palette, swamp green against warm off-white, with one cream accent taken from a young alligator's crossbands and three earthy route colours.

### Primary
- **Swamp Green** (swamp-shell): the app bar, primary buttons, secondary button stroke and text, the selected card border, the road-by-road strip's spine, filled scutes, link text, callout icons, place-marker strokes. Hover deepens to **Wet Swamp** (swamp-shell-hover).

### Secondary
- **Crossband Cream** (crossband-cream): the "Gator" half of the wordmark, the Recommended tag, the irregular crossband strip under the app bar, the 4px glow on a card whose score just changed, text selection, saved-place marker fill, and the core of the hovered-road highlight on the map.

### Tertiary (route colours)
- **Cypress Green** (route-1), **Blackwater Blue** (route-2), **Tannin Brown** (route-3): one per candidate route, in result order. Used for the route's map line and its card swatch, nowhere else.

### Neutral
- **Warm Off-White** (ground): the page and panel ground; also the text colour on the shell (on-shell) and the casing around route lines.
- **Sage Mist** (on-shell-muted): secondary text on the shell (the "Camden County road conditions" area label).
- **Card Cream** (card): resting cards, callouts, hover rows, map control buttons.
- **Reed Tint** (card-tint): tags, button-secondary hover, suggestion hover, disabled input, skeleton shimmer.
- **Paper** (paper): raised, active surfaces: text inputs, the suggestions list, the selected route card, the rating-progress callout.
- **Gator Ink** (ink): all primary text and the focus ring.
- **Muted Ink** (ink-muted): secondary text, metadata, hint copy, the input hover border.
- **Hairline** (line): card borders, dividers, panel edge. **Strong Hairline** (line-strong): input borders, empty scute outlines, map control border, scrollbar thumb.
- **Brick** (error) on **Brick Tint** (error-tint): the error callout and invalid-field state only.

### Named Rules
**The Never-Neutral Rule.** No pure black and no cool grey. Text is green-black ink; grounds and lines lean warm.

**The Cream Is Earned Rule.** Crossband cream marks the gator identity and the single most important state on screen (recommended, just changed, selected road). It is never a background fill for panels or a generic accent.

**The Route Colour Is Identity Rule.** Each route keeps its colour for its whole life on screen; colours are never reused for status, and a route is always also named in text.

## Typography

**Display Font:** Big Shoulders Display (with Arial Narrow, sans-serif), self-hosted variable woff2
**Body Font:** Overpass (with system-ui, -apple-system, Segoe UI, sans-serif), self-hosted variable woff2

**Character:** Condensed, bold highway-sign capitals for names and headings over a highway-sign text face whose lineage keeps figures plain and readable. The pairing says "road" without any road imagery.

### Hierarchy
- **Wordmark** (Big Shoulders 800, 1.875rem, line-height 1, 0.02em, uppercase): "NAVI-GATOR" in the app bar only.
- **Display** (Big Shoulders 800, 2.25rem, 1.05, 0.01em, uppercase, balanced wrap): the panel's state heading ("Plan a trip").
- **Headline** (Big Shoulders 800, 1.75rem, 1.05, uppercase): the verdict and "Routes" headings.
- **Figure** (Overpass 800, 1.625rem, 1.1, -0.01em, tabular): the route card's road score.
- **Title** (Overpass 700, 1.0625rem, 1.3): route card names ("via Marlton Pike"), the trip line, large button text; button text at normal size is Overpass 700 1rem; section titles (h3) are Overpass 700 1rem.
- **Body** (Overpass 400, 1rem, 1.5): running text; ledes and verdict copy cap at 44 to 46ch.
- **Label** (Overpass 700, 0.9375rem): field labels; card metadata runs at the same size in 400 muted ink with tabular numerals.
- **Caption** (Overpass 400, 0.8125rem): the small "Trip" label, "road score / 5", tags (tags at 700).

### Named Rules
**The Sign-Capitals Rule.** Big Shoulders appears only as uppercase 800 in the wordmark and the h1/h2 headings. Figures, labels and body never use it.

**The Tabular Figures Rule.** Every number a driver compares (minutes, kilometres, road scores, the elapsed clock) is set with tabular numerals.

## Layout

A two-column app shell: a swamp-green app bar (12px 24px padding, 40px gator mark), a 6px crossband strip beneath it, then a grid of a fixed 420px panel and a map filling the rest. The panel scrolls on its own (height of viewport minus the 70px bar and strip); the map stays sticky beside it with a 520px floor.

The panel is a single column with 24px side padding (32px bottom) and an 18px gap between blocks. Inside, rhythm steps down: 14px between form fields, 10px between route cards, 6px between a label and its input, 12px between icon and text. Route cards are a three-column grid: 28px swatch column, name and metadata, score at the right.

At 900px and below the grid collapses to one column: the panel sits above the map (map 60vh, no longer sticky), the panel edge moves to the bottom, and the app bar drops its area label.

## Elevation & Depth

Flat by default; depth comes from tonal steps (ground, card, paper) and hairline borders, not shadows. Shadows appear only where something floats over other content.

### Shadow Vocabulary
- **Dropdown** (`box-shadow: 0 12px 24px -12px rgba(23,33,26,.35)`): the address suggestions list floating over the panel.
- **Map control** (`box-shadow: 0 2px 6px rgba(23,33,26,.15)`): the zoom control over the tiles.
- **Just-rated glow** (`box-shadow: 0 0 0 4px #e6cb80`): a spread ring, not a shadow; held for 2.4s on a card whose score just changed.

### Named Rules
**The Float-Only Shadow Rule.** A shadow means the element floats above something else. Cards, callouts and buttons sit flat.

## Shapes

Gently rounded throughout, with corner size tracking the object's size: 12px for cards, buttons, callouts and the skeleton; 10px for inputs, the suggestions list and the map control; 6px for suggestion rows and map tooltips; 3px for the route swatch and scutes; full pills for tags. Borders are 1px hairlines at rest and become 2px swamp green (or brick, for errors) when something is selected, in progress or invalid; padding drops by 1px to keep the box from shifting.

The one irregular shape is the crossband strip: a 6px band of cream bars of uneven width and spacing across swamp green, never evenly repeating.

## Components

### Buttons
Solid and confident, sized for a thumb even on desktop.
- **Shape:** gently rounded (12px), minimum height 48px; large variant 56px with 1.0625rem text; full width in the panel.
- **Primary:** swamp green with off-white Overpass 700 text, 20px side padding. Used for "Find routes" and "Rate road conditions".
- **Hover / Focus:** hover deepens to wet swamp over 0.15s ease-out; focus is the global 3px ink ring offset 2px. Busy state keeps the label, adds a spinner, and sets a progress cursor at 0.85 opacity.
- **Secondary:** transparent with a 2px swamp-green stroke and swamp-green text; hover fills reed tint. Used for "Stop waiting" and "Plan another trip".
- **Link button:** swamp-green 700 text, underlined with 3px offset ("Change").

### Chips (tags)
- **Style:** pill, Overpass 700 0.8125rem, 2px 10px, reed tint on ink.
- **State:** "Recommended" alone takes crossband cream; "Fastest" and "Smoothest roads" stay reed tint.

### Cards / Containers
- **Route card:** card cream, 1px hairline, 12px corners, 14px padding; a 26x6px swatch in the route's colour, "via <road>" as title, minutes and distance as muted tabular metadata, the road score as a large tabular figure with "road score / 5" beneath. Hover strengthens the border; selected becomes paper with a 2px swamp-green border; a card whose score just changed holds a 4px cream glow for 2.4s.
- **Callout:** card cream, hairline, 12px corners, 14px 16px padding, 20px line icon in swamp green, bold title over muted text. Error variant on brick tint with a brick icon. Progress variant on paper with a 2px swamp-green border, a spinner and a tabular elapsed clock.
- **Skeleton:** 74px card-shaped block shimmering card to reed tint over 1.4s.

### Inputs / Fields
- **Style:** 48px tall, paper, 1px strong-hairline border, 10px corners, 14px side padding; bold label above, 6px gap.
- **Focus:** global 3px ink ring. Hover moves the border to muted ink.
- **Error / Disabled:** invalid becomes a 2px brick border with a brick message and icon below; disabled fills reed tint with muted text.
- **Suggestions:** a floating paper list under the field (10px corners, dropdown shadow), rows 6px-rounded with reed-tint hover.

### Navigation
- **App bar:** swamp green, gator mark (cream body, swamp eye) and the uppercase wordmark at left with "Gator" in cream, area label in sage mist at right; followed by the crossband strip.

### Road-by-Road Strip (signature)
The selected route's roads in driving order, hung from a 4px swamp-green spine on the left. Each row: road name (600) with its length in muted ink, the rating at the right as a tabular figure plus its word ("4.0 good") or "No photos yet", and below, a run of scutes sized to the road's length (three per kilometre, 1 to 14). A scute is a 12x8px plate with corners 3px top, 4px bottom: filled swamp green when the road has ratings, an empty strong-hairline outline when it has no photos. Hovering or focusing a row lights that road on the map with an ink casing and a cream core; rows separate with hairlines.

### Map
Standard light OpenStreetMap tiles. Routes are solid thick offset lanes (0, +7, -7px) so shared stretches sit side by side: unselected routes 6px at 0.9 opacity on a 9px off-white casing, longest drawn first; the selected route 8px fully opaque on a 14px off-white casing, on top. Start and end are paper-filled circles with a 3px ink ring and permanent labels. Saved places are small cream dots with swamp strokes, quieted to 0.25 once a trip is planned. Map controls take card cream, a strong hairline, 10px corners and the map-control shadow.

## Do's and Don'ts

### Do:
- **Do** put primary actions and the app bar on swamp green with off-white text, and keep the panel on warm off-white.
- **Do** set every comparable number in Overpass with tabular numerals.
- **Do** keep Big Shoulders to uppercase 800 for the wordmark and h1/h2.
- **Do** give each route one fixed colour (cypress green, blackwater blue, tannin brown) on both its line and its card swatch, and always name it in text.
- **Do** draw the selected route thicker, opaque and cased in off-white above the others.
- **Do** use scute tiles as the road-length glyph in the road-by-road strip, filled for rated roads and outlined for roads with no photos.
- **Do** signal selection, progress and invalid state with a 2px border (swamp green or brick) and compensate padding by 1px.
- **Do** use the 3px ink focus ring, offset 2px, on every interactive element.

### Don't:
- **Don't** use pure black text or cool grey neutrals.
- **Don't** spend crossband cream on large fills or generic accents; keep it to identity and the single most important state.
- **Don't** reuse a route colour for status or decoration.
- **Don't** put shadows on resting cards, callouts or buttons; shadows are for floating elements only.
- **Don't** swap the light OpenStreetMap tiles for a dark or stylised basemap; a dark map was compared and declined.
- **Don't** draw routes as dashed or dotted trails; the dot trail was dropped because it was hard to see.
