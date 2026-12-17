---
name: The Power Zone Gym, Satnali
description: A one-man strength gym sold by its owner. Near-black floor, one gold accent, the gym's own photos graded dark.
colors:
  ink: "#0b0b0a"
  ink-2: "#141411"
  ink-3: "#1d1c18"
  ink-deep: "#050504"
  ink-block: "#2b2a24"
  line: "#2c2a25"
  fg: "#f3efe6"
  fg-2: "#e2ddd1"
  mute: "#aaa396"
  gold: "#d9b04f"
  gold-2: "#f0cd74"
  on-gold: "#17120a"
  on-gold-mute: "#4a3c1c"
  go: "#6fd48a"
typography:
  display:
    fontFamily: "'Archivo Variable', 'Arial Narrow', sans-serif"
    fontSize: "clamp(3.6rem, 1rem + 9vw, 9.5rem)"
    fontWeight: 800
    lineHeight: .84
    letterSpacing: "-0.015em"
  headline:
    fontFamily: "'Archivo Variable', 'Arial Narrow', sans-serif"
    fontSize: "clamp(2.75rem, 1.6rem + 5vw, 6rem)"
    fontWeight: 800
    lineHeight: 1
    letterSpacing: "-0.01em"
  title:
    fontFamily: "'Archivo Variable', 'Arial Narrow', sans-serif"
    fontSize: "clamp(1.5rem, 1.2rem + 1.2vw, 2.25rem)"
    fontWeight: 800
    lineHeight: 1
  body:
    fontFamily: "'Archivo Variable', system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "'Archivo Variable', system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 600
    lineHeight: 1
rounded:
  sm: "3px"
  md: "4px"
  full: "999px"
components:
  button-gold:
    backgroundColor: "{colors.gold}"
    textColor: "{colors.on-gold}"
    typography: "{typography.label}"
    rounded: "{rounded.full}"
    padding: "0.85rem 1.5rem"
    height: "3.25rem"
  button-gold-hover:
    backgroundColor: "{colors.gold-2}"
    textColor: "{colors.on-gold}"
  button-line:
    backgroundColor: "transparent"
    textColor: "{colors.fg}"
    typography: "{typography.label}"
    rounded: "{rounded.full}"
    padding: "0.85rem 1.5rem"
    height: "3.25rem"
  button-line-hover:
    backgroundColor: "rgb(243 239 230 / .06)"
    textColor: "{colors.fg}"
  button-dark:
    backgroundColor: "{colors.on-gold}"
    textColor: "{colors.gold-2}"
    typography: "{typography.label}"
    rounded: "{rounded.full}"
    padding: "0.85rem 1.5rem"
    height: "3.25rem"
  button-dark-hover:
    backgroundColor: "{colors.ink-deep}"
    textColor: "{colors.gold-2}"
  status-pill:
    backgroundColor: "{colors.ink-2}"
    textColor: "{colors.fg}"
    typography: "{typography.body}"
    rounded: "{rounded.full}"
    padding: "0.45rem 0.85rem 0.45rem 0.7rem"
---

# Design System: The Power Zone Gym, Satnali

## Overview

**Creative North Star: "The Owner's Floor"**

The page is the gym's own floor, seen by the man who runs it. Near-black ground, condensed uppercase display type that reads like gym signage, and the gym's own photos graded dark so the people in them, not stock athletes, carry the page. The thesis is that one coach is the product: the design never shows a team of trainers, counters or testimonials, and it does not invent any fact the gym cannot stand behind.

Density is generous and calm. Sections are separated by hairline rules and large vertical rhythm, not by cards or fills. Gold is the single accent and is spent on the next step: the free-trial action, one emphasized hero line, and one full gold field for the ladies batch. Motion is one authored moment (the hero assembles on load) plus scroll-linked drift on photos. Everything is visible without motion.

Brief note on the build: the direction contract asks for gold as "the single accent". In the build gold also colours a few small text and icon details (coach role line, plan "Good place to start" tag, tick icons, medal figures, the ladies blocks on the day timeline). These are recorded below as they are; new surfaces should prefer the restraint the contract describes.

**Key Characteristics:**
- Near-black ground (#0b0b0a) with warm off-white type (#f3efe6).
- Condensed, very heavy uppercase display (Archivo, width 62 to 75 percent, weight 800).
- One gold accent (#d9b04f) for actions and emphasis; one full gold field for the ladies batch.
- Hairline rules (1px) instead of cards. No card surfaces.
- Owner and gym photos only, graded dark (brightness about .55 to .78).
- Pill buttons and a pill status chip; all other shapes are square or 3 to 4px.

## Colors

A dark, warm-neutral floor with a single warm-gold accent and an off-white foreground. The palette is a near-monochrome neutral family plus one gold, with one green used only for the live-open signal.

### Primary
- **Logo Gold** (#d9b04f, token `gold`): The action colour. Gold filled pill buttons ("Free trial", "Book a free trial on WhatsApp"), the emphasized hero line "Every rep.", the coach role line, the plan "Good place to start" tag, tick icons, and medal figures.
- **Gold Light** (#f0cd74, token `gold-2`): Hover state of gold buttons and the text colour of the dark button on the gold field.
- **Full Gold Field** (#d9b04f as background): The ladies batch section is the only full-bleed gold surface, with text in On Gold. Also used for the ladies block on the day timeline.

### Secondary
- None. The build uses no second hue for interface roles.

### Tertiary
- **Live Green** (#6fd48a, token `go`): Only the status dot when the gym is open. Not used for any other state.

### Neutral
- **Ink Floor** (#0b0b0a, token `ink`): Page background and the colour of text on gold.
- **Ink Panel** (#141411, token `ink-2`): Alternate section background (coach, fees), status pill, the phone action bar, and the plan grid cells.
- **Ink Raised** (#1d1c18, token `ink-3`): The emphasized plan cell and photo placeholders.
- **Ink Deep** (#050504, token `ink-deep`): Hover of the dark button on the gold field.
- **Ink Block** (#2b2a24, token `ink-block`): General-shift blocks on the day timeline.
- **Hairline** (#2c2a25, token `line`): All 1px rules, card-like borders and the grid lines of the day timeline.
- **Warm Off-White** (#f3efe6, token `fg`): Headline and body text on dark, focus ring colour.
- **Soft Off-White** (#e2ddd1, token `fg-2`): Lede and paragraph text at display sizes.
- **Muted Stone** (#aaa396, token `mute`): Secondary text, notes, addresses and captions.
- **On Gold** (#17120a, token `on-gold`): Text on gold; the dark button fill.
- **On Gold Mute** (#4a3c1c): Small labels on the gold field.
- Alpha tones (source values, not separate tokens): fg-line `rgb(243 239 230 / .35)`, fg-wash `rgb(243 239 230 / .06)`, fg-rule `rgb(243 239 230 / .14)`, ink-90 `rgb(11 11 10 / .94)` (solid nav), ink-60 / ink-50 / ink-35 `rgb(11 11 10 / .6 / .5 / .35)` (photo-band gradients), on-gold-line `rgb(23 18 10 / .2)` (rules on gold), shade `rgb(5 5 4 / .55)` (photo shadows).

### Named Rules
**The Gold Is The Next Step Rule.** Gold marks what the visitor should do next, the one emphasized hero line, and the ladies batch. Gold text on dark is for a short label or detail, never a paragraph.

## Typography

**Display Font:** Archivo Variable (with Arial Narrow, sans-serif fallback), loaded via `@fontsource-variable/archivo/wdth.css`.
**Body Font:** Archivo Variable (with system-ui, sans-serif).
**Label Font:** Same family as body; no separate mono or label face.

**Character:** One superfamily used at two widths. Headlines are condensed (`font-stretch` 62 to 75 percent), uppercase, weight 800, set tight, so the words read as gym signage. Body and UI text run at normal width, weight 400 to 600, so the reading voice stays plain and legible for second-language English readers.

### Hierarchy
- **Display** (800, `clamp(3.6rem, 1rem + 9vw, 9.5rem)`, line-height .84, `font-stretch` 62%, uppercase): Hero headline only ("One coach. / Every rep.").
- **Headline** (800, `clamp(2.75rem, 1.6rem + 5vw, 6rem)`, line-height 1, `font-stretch` 68%, uppercase): Section titles (h2). Visit title uses a larger clamp, `clamp(3.25rem, 1.4rem + 8vw, 9rem)`.
- **Title** (800, `clamp(1.5rem, 1.2rem + 1.2vw, 2.25rem)`, line-height 1, uppercase): Program names, sub-headings, plan price is a separate larger case (`clamp(2.25rem, 1.5rem + 2vw, 3.5rem)`, `font-stretch` 64%).
- **Body** (400, 1.0625rem, line-height 1.6): Paragraphs. Lede text scales up with `clamp(1.0625rem, 1rem + .35vw, 1.3125rem)`. Paragraph max-width is set per block (34 to 40rem), roughly 60 to 70 characters.
- **Label** (600, 1rem, line-height 1): Button text. Small meta labels (status, timeline ticks) run at .8125 to .9375rem, weight 400, with tabular numerals.

### Named Rules
**The Condensed Shout Rule.** Only headings use the condensed width and uppercase. Body, buttons' neighbouring copy and notes never do.

## Layout

- Content column: `.wrap` caps width at 84rem and pads inline with `clamp(1.25rem, 4vw, 3.5rem)`.
- Sections use vertical padding `clamp(5rem, 12vw, 10rem)`. The section head stacks title and one line of copy with `gap: 1.25rem`, then `margin-bottom: clamp(2.5rem, 6vw, 4.5rem)`.
- Two-column splits (hero is the left-aligned text over a right-side photo stack; pride, coach, ladies) use `minmax(0, 1.1 to 1.2fr)` against `minmax(0, .8 to 1fr)` with a gutter of `clamp(2rem, 6vw, 6rem)`.
- Plans and visit info use three equal columns; program rows use a three-part grid (name, copy, arrow).
- Spacing is not a token scale in the build. Values are chosen per component from the observed rem steps (.25, .5, .6, .75, .85, 1, 1.15, 1.25, 1.5, 1.75, 2, 2.5, 3, 3.5, 4.5rem). Use these, not new numbers.
- Breakpoints in the build: 40rem (phone action bar appears, status and nav CTA hide), 48rem (program rows become 2-column with copy below; hero photos collapse to a full-bleed single image), 56rem (two-column splits stack), 64rem (desktop nav links hide).
- Mobile first: on phones the page keeps a bottom action bar (Call and Free trial) that is always reachable.

## Elevation & Depth

Flat by default. Depth comes from tonal layering (ink, ink-2, ink-3) and hairline rules, not from shadows. Two floating photo treatments use soft, large-blur shadows, both on imagery: the pride news image and the program peek image, each `0 24px 60px` or `0 30px 60px` in `rgb(5 5 4 / .55)`. No shadow appears on buttons, cards, plans or text.

### Shadow Vocabulary
- **Photo Float** (`box-shadow: 0 24px 60px rgb(5 5 4 / .55)`): The pride news photo with a 6px ink border.
- **Peek Float** (`box-shadow: 0 30px 60px rgb(5 5 4 / .55)`): The program row photo that follows the pointer on fine-pointer devices.

### Named Rules
**The Hairline Not Shadow Rule.** Separation is a 1px `--line` rule or a tonal step. A surface never gets a shadow to look raised.

## Shapes

Two shapes only. Buttons and the status chip are full pills (999px). Everything else is square or nearly square: photos 3px, the peek and the timeline bar 4px, focus rings 2px, the plan grid and rows have no radius. The brand logo is the one circle (50%).

Borders are 1px hairlines. Photos are not framed except the pride news image, which has a 6px ink border that reads as a physical print.

## Components

### Buttons
- **Shape:** Full pill (999px), minimum height 3.25rem, padding .85rem 1.5rem. The nav CTA is 2.75rem high with padding-inline 1.15rem.
- **Gold (primary):** Gold fill, On Gold text, weight 600. Hover moves to Gold Light. Used for the main next step.
- **Line (secondary):** Transparent with a 1px `fg-line` border and Warm Off-White text. Hover sets the border to full `fg` and adds `fg-wash` fill.
- **Dark (on gold field):** On Gold fill with Gold Light text. Hover to Ink Deep.
- **Motion:** Colour and border transitions over .25s on the expo-out curve `cubic-bezier(.16, 1, .3, 1)`. Press scales to .97 (disabled under reduced motion).
- **Hero (rev 2):** three owner photos full-bleed, crossfading every 6 s with a slow zoom-out; a numbered index (01 The floor, 02 Conditioning, 03 Your coach) on the right with gold progress bars, clickable; no autoplay under reduced motion. Copy is in Vikash’s first person.
- **Page motion (GSAP + ScrollTrigger + Lenis, all skipped under reduced motion):** hero assembles once on load; hero photos and the medal band drift on scrub; h2s rise out of a clip mask; content blocks batch-fade up (36px, expo-out, 70ms stagger); the gold ladies field wipes up and its times slide in; the day bar fills from 5 AM and the Now marker drops in; a two-phrase ticker (Satnali, Haryana / Workout hojaye) loops and speeds up with scroll velocity; the closing h2 scales from .86 on scrub; the nav tucks away on scroll down; buttons lean toward the pointer on fine-pointer screens; FAQ answers open with a height transition.

### Status Pill
- **Style:** Ink Panel background, 1px Hairline border, pill radius. A dot before the text is Muted Stone when closed and Live Green when open. The text is computed live from the schedule (main.ts).

### Cards / Containers
- None. Programs, plans, schedule and visit details are rows, grid cells or hairline-ruled blocks. Plan cells sit on a 1px `line` grid with Ink Panel fill (emphasized cell uses Ink Raised).

### Inputs / Fields
- None on the page. Contact is through links and WhatsApp.

### Navigation
- **Style:** Fixed header, transparent over the hero, turning to `rgb(11 11 10 / .94)` with a Hairline bottom border once the page scrolls past 40px. Brand is the round logo, a bold condensed wordmark, and a muted "Gym · Satnali" line that hides on phones.
- **Links:** Muted Stone, weight 400, .9375rem; hover to Warm Off-White. Links hide below 64rem; the Free trial gold button stays on tablets and hides on phones (the bottom bar takes over).

### Program Row (signature)
- Rows are separated by hairlines. Each row is a three-part grid: condensed title, muted sentence, arrow icon. On hover or focus the title turns Logo Gold and shifts 0.35rem right, the arrow shifts .25rem. On fine pointers a 17rem photo follows the pointer.

### Day Timeline (signature)
- A 17-column hairline grid bar, five-to-ten PM window, with Ink Block general-shift blocks and gold ladies blocks. A "Now" marker is a 2px Warm Off-White line with a pill label. Hidden on Sunday and outside 5 AM to 10 PM.

## Do's and Don'ts

### Do:
- **Do** use gold for the single next action on a view, and for the one emphasized line in a hero.
- **Do** use the condensed uppercase display only for headings and figures (prices, slot times, medal names).
- **Do** separate sections with hairline rules and vertical rhythm, as the Layout section describes.
- **Do** use only photos of the owner, the floor and gym-owned material, graded dark (brightness .55 to .78, saturate .7 to .85).
- **Do** keep pill radius for actions and the status chip; keep everything else square or 3 to 4px.
- **Do** keep the live status and timeline computed from the schedule, and keep reduced-motion users at full visibility.

### Don't:
- **Don't** add cards with fills, shadows or rounded corners to hold content; use hairlines.
- **Don't** use shadows on buttons, text or rows. Shadows exist only on floating photos.
- **Don't** introduce stock athletes, stat counters, testimonials, or invented member numbers. Only facts the gym can stand behind.
- **Don't** introduce a second accent hue or a second gold field beyond the ladies batch.
- **Don't** set long paragraphs in gold or in the condensed display width.
- **Don't** add new spacing values outside the observed rem steps without a reason.

## Sidecar

Extensions (shadows, motion, breakpoints, colour metadata, component snippets) are in `design.json` next to this file, under `.impeccable/`.

<!-- Not canonized: the build has no kickers or eyebrows, no hard offset shadows, no glyph icons (icons are inline SVG line symbols), and no system display face. Nothing from the craft-floor refusal list is recorded as a rule. -->
