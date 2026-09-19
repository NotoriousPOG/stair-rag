---
name: STAIR-RAG
description: Carbon-faithful teaching lab for table-of-contents retrieval. Light canvas, charcoal type, IBM Blue as the only accent, square corners.
colors:
  primary: "#0f62fe"
  on-primary: "#ffffff"
  primary-hover: "#0050e6"
  primary-pressed: "#002d9c"
  ink: "#161616"
  ink-muted: "#525252"
  ink-subtle: "#6f6f6f"
  canvas: "#ffffff"
  surface-1: "#f4f4f4"
  surface-2: "#e0e0e0"
  inverse-canvas: "#161616"
  inverse-surface: "#262626"
  inverse-ink: "#f4f4f4"
  inverse-ink-muted: "#c6c6c6"
  hairline: "#e0e0e0"
  hairline-strong: "#161616"
  leaf: "#0f62fe"
  path: "#0043ce"
  chunk: "#525252"
  success: "#198038"
  warning: "#b28600"
  error: "#da1e28"
  dark-canvas: "#161616"
  dark-surface: "#262626"
  dark-ink: "#f4f4f4"
  dark-primary: "#78a9ff"
typography:
  display-lg:
    fontFamily: "IBM Plex Sans"
    fontSize: 42px
    fontWeight: 300
    lineHeight: 1.2
    letterSpacing: 0
  headline:
    fontFamily: "IBM Plex Sans"
    fontSize: 28px
    fontWeight: 400
    lineHeight: 1.25
    letterSpacing: 0
  title:
    fontFamily: "IBM Plex Sans"
    fontSize: 20px
    fontWeight: 400
    lineHeight: 1.4
    letterSpacing: 0
  body:
    fontFamily: "IBM Plex Sans"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: 0.16px
  body-sm:
    fontFamily: "IBM Plex Sans"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 1.4
    letterSpacing: 0.16px
  label:
    fontFamily: "IBM Plex Sans"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 1.29
    letterSpacing: 0.16px
  button:
    fontFamily: "IBM Plex Sans"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 1.29
    letterSpacing: 0.16px
  mono:
    fontFamily: "IBM Plex Mono"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 1.4
    letterSpacing: 0
rounded:
  none: 0px
spacing:
  xxs: 4px
  xs: 8px
  sm: 12px
  md: 16px
  lg: 24px
  xl: 32px
  xxl: 48px
  section: 64px
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    typography: "{typography.button}"
    rounded: "{rounded.none}"
    padding: 12px 16px
  button-secondary:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.inverse-ink}"
    typography: "{typography.button}"
    rounded: "{rounded.none}"
    padding: 12px 16px
  button-ghost:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.primary}"
    typography: "{typography.button}"
    rounded: "{rounded.none}"
    padding: 12px 16px
  panel:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    rounded: "{rounded.none}"
    padding: 24px
  input:
    backgroundColor: "{colors.surface-1}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    rounded: "{rounded.none}"
    padding: 12px 16px
  tab-selected:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: 16px 20px
  top-nav:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.none}"
    height: 48px
---

## Overview

The visual reference is IBM Carbon on ibm.com: white canvas, charcoal type, IBM Blue `#0f62fe`, square corners, IBM Plex Sans at weight 300 for large titles. That is the honest match for a paper from IBM Research. The lab is a teaching console, not a marketing landing page. Product UI (ToC tree, comparison columns, validator list) is the visual, not generated screenshots.

## Colors

IBM Blue is reserved for primary actions, selected ToC leaves, focus underlines, and links. Charcoal carries type and the secondary button. Gray-10 (`surface-1`) bands alternate sections. Success, warning, and error use Carbon greens/yellows/reds and are never the only encoding of state (pair with text). Dark mode, when `prefers-color-scheme: dark`, inverts to Gray-100 canvas and Blue-40 `#78a9ff`.

## Typography

IBM Plex Sans for UI, IBM Plex Mono for leaf ids (`3.1.2`). Display titles stay weight 300. Body is 16px with 0.16px tracking. No type smaller than 14px. No all-caps overlines.

## Layout

4px grid. Content max-width 1280px. Method and Workflow are stacked reading pages. Lab is a two-column workspace (tree | results) that stacks under 768px. ToC workshop is editor above, report below.

## Elevation & Depth

No drop shadows. Hierarchy is hairline borders and `canvas` vs `surface-1`. Focus is a 2px IBM Blue underline on inputs and a 2px outline on buttons.

## Shapes

Radius 0 on buttons, cards, inputs, and the tree. Status chips may use 2px only if needed; prefer plain text.

## Components

Primary button is solid IBM Blue. Secondary is charcoal. Tabs are a bottom-ruled strip; selected tab has a 2px blue underline. The ToC tree is a nested list: current path uses `path` blue, selected leaf uses a solid blue left bar. Chunk hits use charcoal, never a second brand color.

## Do's and Don'ts

Do keep corners square. Do label paper metrics as Kumar et al. (2026). Do keep STAIR-lite visually distinct from the paper's finetuned STAIR.

Do not add a second brand color. Do not use purple AI gradients. Do not use em-dashes in UI copy. Do not put a small kicker line above headings. Do not fake a 82.6% badge on the playbook lab.
