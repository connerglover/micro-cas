---
version: 1
slug: "website-index-html"
primary_target: "website/index.html"
related_targets: ["website/styles.css","website/app.js","website/figure.js"]
---

# Website: students first, installer included

Scope: website/index.html (licenses.html shares the stylesheet). Mode: Persuade, with one operating
section, the installer. Audience: students new to MicroCAS, on a computer, a TI-84 EVO at hand.
Job: understand in seconds that the calculator will give exact answers with working; connect; install.
Proof: real typed lines, answers, steps and screens taken from the engine; the figures are drawn to scale.
Constraints: installer.js, transport.js and isolation.js unchanged; every element id app.js uses stays;
fonts self-hosted (COEP); no claim of a hardware test; no request to other sites.
User's answers: win over students new to it; look chosen on the decision page: "Coloured Euclid"
(`.impeccable/mocks/decision/pick.html`), code-led.
Changed from the sketch on purpose: the blue shape was not the square on any side; the built figure is
the true one of Euclid I.47, mirrored so the large tilted blue square still rises to the upper right.

Changed on the user's request (2026-12-29): every example is shown as a printed formula, and the examples
come from the whole maths course. The hero figure is one of five, chosen by class; the squares are the
geometry one. This replaces the triangle-only wording below.

## Direction contract

THESIS: mathematics proved with coloured shapes instead of claims; it refuses the product-shot hero with
feature cards. Every figure on the page is a correct one, and the answer beside it is the engine's own.

OWN-WORLD: Byrne's Euclid of 1847. White page, flat woodblock red #d8352a, yellow #f2b705, blue #1f4e9c
and black #151515, heavy black and dotted rules, engraved red initials, coloured shapes set inside
sentences in place of words. IM Fell Great Primer for headings, IM Fell DW Pica for text; Public Sans only
for what is typed, file names and the log. Square corners, no shadows.

STORY: sees a problem turned into an exact answer; tries the figure; reads five short proofs of what it does,
one with every step and the calculator's own screens; connects the EVO; each file fills one triangle of
the figure; opens CAS.

FIRST VIEWPORT: plain nav at the top left; left column the 74px heading "To find the exact answer to a given
problem", an engraved red initial with one sentence, and the blue block button "Connect your EVO";
right half the large figure: yellow right triangle, black, red and blue squares on its sides, two black
points to pull, and the typed line with its exact answer at the lower right.

FORM: illustrated proof, the decision page's pick (Coloured Euclid); SEED REFERENCE seed:aa4e9932c8a07c0d.
Signature interaction: pull the triangle's points; squares, typed line and exact answer follow.
Motion: the figure constructs itself once on load; files fill triangles as they are acknowledged. Nothing else moves.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
