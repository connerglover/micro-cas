---
name: MicroCAS website
description: Exact answers proved with coloured shapes, after Byrne's Euclid of 1847.
colors:
  red: "#d8352a"
  yellow: "#f2b705"
  blue: "#1f4e9c"
  black: "#151515"
  white: "#ffffff"
typography:
  display:
    fontFamily: '"Figures", "Fell Title", "Palatino Linotype", Palatino, serif'
    fontSize: "clamp(2.75rem, 5.15vw, 4.75rem)"
    fontWeight: 400
    lineHeight: 1.02
  headline:
    fontFamily: '"Figures", "Fell Title", "Palatino Linotype", Palatino, serif'
    fontSize: "clamp(2.1rem, 3.6vw, 3.25rem)"
    fontWeight: 400
    lineHeight: 1.06
  title:
    fontFamily: '"Figures", "Fell Title", "Palatino Linotype", Palatino, serif'
    fontSize: "1.75rem"
    fontWeight: 400
    lineHeight: 1.2
  answer:
    fontFamily: '"Formulae", "Cambria Math", "STIX Two Math", math'
    fontSize: "clamp(1.75rem, 2.9vw, 2.625rem)"
    fontWeight: 400
    lineHeight: 1.2
  body:
    fontFamily: '"Figures", "Fell", "Palatino Linotype", Palatino, serif'
    fontSize: "1.375rem"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "lining-nums"
  button:
    fontFamily: '"Figures", "Fell", "Palatino Linotype", Palatino, serif'
    fontSize: "1.6875rem"
    fontWeight: 400
    lineHeight: 1.4
  button-plain:
    fontFamily: '"Figures", "Fell", "Palatino Linotype", Palatino, serif'
    fontSize: "1.25rem"
    fontWeight: 400
    lineHeight: 1.4
  typed:
    fontFamily: '"Caret", "Public Sans", system-ui, sans-serif'
    fontSize: "0.92em"
    fontWeight: 500
    lineHeight: 1.4
  field:
    fontFamily: '"Caret", "Public Sans", system-ui, sans-serif'
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.4
rounded:
  none: "0"
  dot: "50%"
spacing:
  edge: "clamp(20px, 5.55vw, 80px)"
  gap: "clamp(80px, 11vw, 160px)"
  column-gap: "clamp(40px, 7vw, 100px)"
  map-gap: "3px"
components:
  button-primary:
    backgroundColor: "{colors.blue}"
    textColor: "{colors.white}"
    typography: "{typography.button}"
    rounded: "{rounded.none}"
    padding: "20px 34px"
  button-primary-hover:
    backgroundColor: "{colors.black}"
    textColor: "{colors.white}"
  button-primary-active:
    backgroundColor: "{colors.red}"
    textColor: "{colors.white}"
  button-primary-disabled:
    backgroundColor: "{colors.white}"
    textColor: "{colors.black}"
  button-plain:
    backgroundColor: "transparent"
    textColor: "{colors.black}"
    typography: "{typography.button-plain}"
    rounded: "{rounded.none}"
    padding: "12px 20px"
  button-plain-hover:
    backgroundColor: "{colors.black}"
    textColor: "{colors.white}"
  navigation:
    textColor: "{colors.black}"
    typography: "{typography.body}"
    padding: "12px 0"
  engraved-initial:
    backgroundColor: "{colors.red}"
    textColor: "{colors.white}"
    padding: "0 18px"
  typed-line:
    typography: "{typography.typed}"
    rounded: "{rounded.none}"
    padding: "6px 12px"
  input-search:
    backgroundColor: "{colors.white}"
    textColor: "{colors.black}"
    typography: "{typography.field}"
    rounded: "{rounded.none}"
    padding: "10px 14px"
  notice:
    backgroundColor: "{colors.white}"
    textColor: "{colors.black}"
    rounded: "{rounded.none}"
    padding: "14px 20px"
  stage-current:
    backgroundColor: "{colors.red}"
    textColor: "{colors.white}"
    size: "50px"
  stage-done:
    backgroundColor: "{colors.black}"
    textColor: "{colors.white}"
    size: "50px"
  file-cell:
    backgroundColor: "{colors.white}"
  file-cell-sending:
    backgroundColor: "{colors.black}"
  file-cell-archive:
    backgroundColor: "{colors.blue}"
  file-cell-ram:
    backgroundColor: "{colors.red}"
---

# Design System: MicroCAS website

## Overview

**Creative North Star: "The Coloured Euclid"**

The site is a page from Oliver Byrne's Euclid of 1847, put to work for a calculator. Flat red, yellow, blue and black shapes on white paper do the proving. Old-style type states each problem, and the answer stands beside its figure.

The figures are the argument. A coloured shape can take the place of a word inside a sentence. Whole sections can be one figure: a page cut in halves, or a yellow field where each file fills a triangle. The page has no cards, gradients or shadows.

Every figure is drawn true, and every answer is the one the engine gives. Words are plain and short. Headings name the class and set a problem, such as "In algebra, to complete a square". The examples come from the whole maths course, not only geometry.

**Key Characteristics:**

- White paper and four flat inks: red, yellow, blue and black.
- Large true figures, heavy black lines and round dotted lines.
- IM Fell type for reading; Public Sans only for what is typed, file data and the log.
- Engraved red initials that open an exercise.
- Square corners, solid rules and no shadows.
- Little motion: the first figure builds itself, and the page answers the reader's hand and the file transfer.

## Colors

The palette is four woodblock inks printed flat on white paper.

### Primary

- **Vermilion** (`red`): engraved initials, link underlines, the current stage, the RAM file, help markers and the footer field. It is also the pressed button.

### Secondary

- **Prussian Blue** (`blue`): the main action, archive files, and one part of a figure. It is also the browser accent for native controls.

### Tertiary

- **Chrome Yellow** (`yellow`): the install field, figure parts, link hover and selected text.

### Neutral

- **Block Black** (`black`): text, rules, figure lines, focus outlines, hover fills and finished stages.
- **Paper White** (`white`): the page, text on red, blue and black, fields, notices and files not yet sent.

### Named Rules

**The Four Inks Rule.** Use red, yellow, blue and black on white, always at full strength. Do not add tints, gradients or a fifth ink.

**The Ink Names a Part Rule.** In one exercise, a colour stands for the same part in the figure, in the sentence and in the steps. If the red piece is red in the figure, it is red in the words.

**The Reading Pairs Rule.** Set black text on white or yellow. Set white text on red, blue or black. White on yellow is 1.8:1 and cannot be read.

## Typography

**Display Font:** IM Fell Great Primer (`Fell Title`), then Palatino Linotype, Palatino, serif.
**Body Font:** IM Fell DW Pica (`Fell`), regular and italic, with the same fallbacks.
**Figures Font:** Libre Caslon Text (`Figures`), for the digits 0 to 9 only.
**Formula Font:** Garamond-Math (`Formulae`), a subset, for MathML only.
**Typed Font:** Public Sans, then system-ui, sans-serif.

The Fell faces are rough and warm, like letterpress. Public Sans is plain, so what you type looks different from what you read. All fonts are self-hosted, because the page allows no font request to another site.

### Hierarchy

- **Display** (400, clamp(2.75rem, 5.15vw, 4.75rem), 1.02): the page heading, balanced over its lines.
- **Headline** (400, clamp(2.1rem, 3.6vw, 3.25rem), 1.06): one problem for each section.
- **Title** (400, 1.75rem, 1.2): install stages, list groups and the transfer status. Help questions use 1.6rem.
- **Formula** (400, clamp(1.75rem, 2.9vw, 2.625rem), 1.2): the problem and its exact answer, with real fractions, roots, sums and integrals. Steps and the long list use a smaller size.
- **Body** (400, 1.375rem, 1.45): reading text, at most 34em wide. It is 1.1875rem at 760px and below. The hero sentence is larger (1.5625rem, 1.4).
- **Italic body**: labels such as Type, step names, captions and short hints. Italic does the work that bold does elsewhere.
- **Typed** (500, 0.92em, 1.4): typed lines. The search field uses 1rem, the file table 0.9375rem and the log 0.875rem, all at weight 400.
- **Q. E. D.** (400, clamp(4.5rem, 15vw, 13rem), 0.9): the closing mark in the footer.

### Named Rules

**The Caslon Digits Rule.** IM Fell draws 1 like a capital I, and 0 like the letter o. Keep `Figures` first in both serif stacks, so that every digit comes from Libre Caslon. It is scaled to 92% to sit with the Fell letters. The same file, as `Caret` at 125%, draws the ^ in typed lines.

**The Typed Rule.** Public Sans is only for what is typed, file names, the file table and the log. Headings, buttons, labels and help stay in Fell.

**The One Weight Rule.** The serif has one weight, 400. Show importance by size, italic or colour, never by a false bold.

## Layout

Content sits in a centred column of at most 1440px, with `edge` as the side margin and `gap` between sections. The halves, the install field and the footer run the full width of the window. Fields keep their content on the same margins as the rest.

Most sections have two columns: a figure and its words, or a heading and its list. Columns are not always equal: the hero is 40 to 60, and the slope field and the installer are 5 to 6. The side with the figure changes from section to section. The hero fills the window up to 900px, with its figure on the right.

| Width | Change |
| --- | --- |
| Up to 1100px | Lists, installer and help become one column. Hero type and buttons get smaller. Step names sit above their text. |
| Up to 760px | Everything becomes one column and body text gets smaller. The page of halves is cut again: the first half on top, the rest below it. |

The halves stay true halves at both cuts. Do not change their ratios to fit content.

## Elevation & Depth

There are no drop shadows. Depth comes from flat colour next to flat colour, and from solid rules. The one `box-shadow` in the CSS is an inset line (`inset 0 0 0 2px`) that draws the border of a plain button.

**The Flat Print Rule.** Nothing floats above the page. To set something apart, give it a rule, a border or a full field of ink.

## Shapes

Corners are square. Round forms are real circles or true curves: the points of the figure, the dots of a dotted line, and the connection dot.

**Lines in figures** (in the units of each figure):

- Heavy line: 7, with sharp corners. It marks a side or an edge.
- Dotted line: 7, round dots 14 apart. It marks a second curve, a level, or a part that is missing.
- Slope stroke: 6. Blue rises, red falls, black is level.
- Axis: 1.5.

**Rules in the page:** 5px opens a list, 2px divides rows and steps, and 1px divides the long index. Notices have a 4px border. Calculator screens have a thick black frame (clamp(8px, 1vw, 14px)).

## Components

### Buttons

Buttons are solid blocks of ink with square corners.

- **Primary:** Prussian Blue with white text (padding 20px 34px). Hover is black. Pressed is red.
- **Disabled:** white with black text and a 2px dashed outline. It stays readable, because it also tells the state, such as "Installing…".
- **Plain:** no fill, a 2px line, smaller type (padding 12px 20px). Hover is black with white text. Use it for Stop, Disconnect, Copy details and Install again.
- **Focus:** a 4px black outline, 4px away from the control. It is white in the blue half and in the footer. This is the focus style for the whole site.

### Links and navigation

Links keep the text colour and have a 2px red underline. Hover puts yellow behind them, or white on the yellow and red fields. The main navigation is a plain row of words at the top left with no underline; hover adds a 3px red one.

### Engraved initial

The first letter of an exercise is white on a red block with an engraved border (`--engraving`). It is a drop cap 90px high, and 120px in the hero. It is drawn with `::first-letter`, so the word stays whole for screen readers. Use one for each exercise at most, on its opening sentence.

### Shape in a sentence

A small SVG shape (0.95em high) stands in the line where Byrne would put one. Keep the word beside it when the sentence needs it. When the shape replaces the word, add hidden text with the word. Do not let the shape break away from its punctuation.

### Formula and typed line

The problem and its answer stand together as one formula, set as a maths book prints it. Under it, Type in italic and the typed line in a 2px box. The typed line must be real MicroCAS input, and the formula must say what the engine returns for it, with no change of value. Formulas are MathML, so they stay text: sharp at any size and readable by screen readers. A term may take red or blue when it is a part of the figure beside it.

### The pulled figure

This is the signature figure. It has one figure for each of five classes: a parabola (algebra), the squares on a right triangle (geometry), an angle in a circle (trigonometry), the space under a curve (calculus) and nine columns of counts (probability). Words above it choose the class. It opens on trigonometry. The black points can be pulled, or moved with the arrow keys; the shapes, the formula and the typed line follow. Each possible answer is in a table in `website/figure.js`. If a range grows, get the new answers from the engine first.

The points are sliders with a name and a value for screen readers. Each has a larger invisible area to touch, grows a little on hover, and shows a black ring on focus.

### Calculator screens

Screens are pictures drawn by MicroCAS on a PC, in a thick black frame, three in a row. The caption says where they come from. Do not present them as photographs, and do not draw one by hand.

### Stages

Three numbered squares (50px) give the real order of the install. The current one is red, finished ones are black, and later ones have only a 3px line.

### File triangles

The map has one triangle for each file in the package manifest. Two triangles make a square, with eight squares in a row. The number of files changes with each release, so the map, the counts and the sentence beside it are all built from the manifest. An unfinished last row is correct; do not fill it out.

A triangle is white before its file is sent and black while it is being sent. It then becomes blue for archive or red for RAM. A failed file has black and white stripes. The colour changes only on a real event from the installer. The map is hidden from screen readers; the status text, the count, the progress element and the file table say the same.

### Notices, fields and lists

A notice is a white box with a 4px black border, with words that say what to do. Success opens with "Which was to be done." The search field is white with a 2px black border. The file table scrolls in its own 340px box under a black heading row. Help questions open from a triangle that turns a quarter: red on white, black on yellow.

### Motion

- The first figure grows to its size once, in 1.4s (0.9s when another class is chosen), and follows a pulled point in 0.45s. Both slow down at the end.
- A file triangle changes colour in 0.35s, a help marker turns in 0.25s, and a point grows in 0.2s, all with `cubic-bezier(.16, 1, .3, 1)`.
- With reduced motion, the figure moves at once and all transitions are off.

### Evidence

Captures of this design are in `.impeccable/review/` on the machine that built it (git ignores the folder). They show the page at several widths and the installer states. They are browser captures and do not prove an install on a real calculator. The plan for the page is in `.impeccable/surfaces/website-index-html.md`. The calculator engine has its own document, `docs/DESIGN.md`.

## Do's and Don'ts

### Do:

- **Do** take every answer, step and calculator screen from the engine.
- **Do** draw every figure true: equal areas equal, halves half, curves from their formula.
- **Do** keep one colour for one part through the figure, the sentence and the steps.
- **Do** keep `Figures` first in the serif stacks, and check 1 and 0 in new text.
- **Do** build file counts and the triangle map from the package manifest.
- **Do** state each state in words as well as in colour.
- **Do** write plain, short English.

### Don't:

- **Don't** add tints, gradients, drop shadows or rounded corners.
- **Don't** set white text on yellow.
- **Don't** use a coloured shape as mere decoration; it must be a figure, a part of one, or a file.
- **Don't** use Public Sans for headings, buttons or reading text.
- **Don't** write the number of package files into the design or the layout.
- **Don't** move a triangle or a counter before the installer reports it.
- **Don't** say or suggest that a test on a real calculator was done when it was not.
