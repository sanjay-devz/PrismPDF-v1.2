---
name: "PrismPDF — Kinetic Student PDF Studio"
description: "A vibrant, high-animation, dark-mode-first design system with deep midnight indigo surfaces and electric lime, hot coral, cyber cyan, and solar amber accents."
---

## Overview

PrismPDF is an energetic, animated cartoon-style PDF studio built for students. Crisp white halftone-dotted surfaces let vibrant comic fills—acid lime, hot coral, cyber cyan, solar amber, and electric violet—pop inside thick `#0B0D1F` ink outlines with tactile offset cartoon shadows, bouncy squash-and-stretch micro-animations, and a friendly Paper Pal mascot.

## Colors

The default theme polarity is **Light Mode** (`#FFFFFF` crisp white background, `#F1F5F9` subtle container surfaces) paired with vibrant, high-contrast cartoon fills that always use `#0B0D1F` dark ink for >= 5.5:1 WCAG AA readability.

```yaml
colors:
  lime: "#A3E635"
  on-lime: "#0B0D1F"
  coral: "#FF4D6D"
  on-coral: "#0B0D1F"
  cyan: "#22D3EE"
  on-cyan: "#0B0D1F"
  amber: "#FBBF24"
  on-amber: "#0B0D1F"
  violet: "#A78BFA"
  on-violet: "#0B0D1F"
  dark:
    primary: "#A3E635"
    on-primary: "#0B0D1F"
    primary-container: "#1E2452"
    on-primary-container: "#E2E8F0"
    secondary: "#FF4D6D"
    on-secondary: "#0B0D1F"
    secondary-container: "#3B122B"
    on-secondary-container: "#FFD6DE"
    tertiary: "#22D3EE"
    on-tertiary: "#0B0D1F"
    tertiary-container: "#0F2F42"
    on-tertiary-container: "#CFFAFE"
    error: "#FB7185"
    on-error: "#0B0D1F"
    error-container: "#4C0519"
    on-error-container: "#FFE4E6"
    background: "#0B0D1F"
    on-background: "#F8FAFC"
    surface: "#0B0D1F"
    surface-dim: "#070814"
    surface-bright: "#1E2452"
    surface-container-lowest: "#070814"
    surface-container-low: "#11142D"
    surface-container: "#15193B"
    surface-container-high: "#1D224D"
    surface-container-highest: "#262D63"
    on-surface: "#F8FAFC"
    surface-variant: "#262D63"
    on-surface-variant: "#CBD5E1"
    outline: "#94A3B8"
    outline-variant: "#334155"
    inverse-surface: "#F8FAFC"
    inverse-on-surface: "#0B0D1F"
    inverse-primary: "#365314"
    shadow: "#000000"
    scrim: "#000000"
  light:
    primary: "#4D7C0F"
    on-primary: "#FFFFFF"
    primary-container: "#ECFCCB"
    on-primary-container: "#1A2E05"
    secondary: "#BE123C"
    on-secondary: "#FFFFFF"
    secondary-container: "#FFE4E6"
    on-secondary-container: "#4C0519"
    tertiary: "#0E7490"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#CFFAFE"
    on-tertiary-container: "#164E63"
    error: "#BA1A1A"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#93000A"
    background: "#FFFFFF"
    on-background: "#0B0D1F"
    surface: "#FFFFFF"
    surface-dim: "#E2E8F0"
    surface-bright: "#FFFFFF"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F1F5F9"
    surface-container: "#E2E8F0"
    surface-container-high: "#CBD5E1"
    surface-container-highest: "#94A3B8"
    on-surface: "#0B0D1F"
    surface-variant: "#E2E8F0"
    on-surface-variant: "#475569"
    outline: "#64748B"
    outline-variant: "#CBD5E1"
    inverse-surface: "#0B0D1F"
    inverse-on-surface: "#F8FAFC"
    inverse-primary: "#A3E635"
    shadow: "#0B0D1F"
    scrim: "#0B0D1F"
```

## Typography

Chunky, bubbly **Fredoka** display headings give the interface unmistakable animated cartoon personality, paired with **Instrument Sans** for crisp body copy and **Red Hat Mono** for file badges and comic sound-effect tags.

```yaml
typography:
  display-lg:
    fontFamily: "Fredoka"
    fontSize: 60px
    fontWeight: 700
    lineHeight: 64px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Fredoka"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 38px
    letterSpacing: -0.25px
  display-md:
    fontFamily: "Fredoka"
    fontSize: 40px
    fontWeight: 700
    lineHeight: 46px
    letterSpacing: -0.25px
  display-md-mobile:
    fontFamily: "Fredoka"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 34px
    letterSpacing: 0px
  headline-lg:
    fontFamily: "Fredoka"
    fontSize: 34px
    fontWeight: 700
    lineHeight: 40px
    letterSpacing: 0px
  headline-lg-mobile:
    fontFamily: "Fredoka"
    fontSize: 24px
    fontWeight: 700
    lineHeight: 30px
    letterSpacing: 0px
  headline-md:
    fontFamily: "Fredoka"
    fontSize: 22px
    fontWeight: 700
    lineHeight: 28px
    letterSpacing: 0px
  title-lg:
    fontFamily: "Fredoka"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Instrument Sans"
    fontSize: 18px
    fontWeight: 400
    lineHeight: 28px
    letterSpacing: 0px
  body-md:
    fontFamily: "Instrument Sans"
    fontSize: 15px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Instrument Sans"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0.1px
  label-lg:
    fontFamily: "Instrument Sans"
    fontSize: 15px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0.1px
  label-md:
    fontFamily: "Instrument Sans"
    fontSize: 13px
    fontWeight: 600
    lineHeight: 18px
    letterSpacing: 0.2px
  label-sm:
    fontFamily: "Instrument Sans"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.3px
  mono-md:
    fontFamily: "Red Hat Mono"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0px
  mono-sm:
    fontFamily: "Red Hat Mono"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.2px
```

## Layout & Spacing

Spacious `max-w-7xl` desktop layout with 4-column kinetic tool grid and single-column responsive mobile layout (`390px`) with full-width tap targets.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 64px
  page-margin: 24px
```

## Elevation & Depth

Layered dark indigo surfaces (`surface` -> `surface-container-low` -> `surface-container`) with crisp colored hairline borders and subtle ambient glow on active/hovered cards.

## Shapes

Bold rounded cards (`18px`–`24px`) paired with pill buttons and floating status tags (`9999px`).

```yaml
rounded:
  sm: 6px
  DEFAULT: 12px
  md: 12px
  lg: 18px
  xl: 24px
  full: 9999px
```

## Motion & Micro-interaction

High-energy, expressive motion: continuous floating document cards, marquee ticker, animated progress simulation on upload, and snappy hover lifts (`180ms`–`220ms`). Respect `prefers-reduced-motion`.

```yaml
motion:
  state-change:
    duration: 150ms
    delay: 0ms
    timingFunction: ease-out
  card-lift:
    duration: 220ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
```

## Voice & Content Strategy

Energetic, direct, and student-first. Short punchy hooks paired with clear action labels.
