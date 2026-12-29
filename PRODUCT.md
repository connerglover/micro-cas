# MicroCAS installer

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Implementation choice under the user's standing instruction to work autonomously:
static HTML, CSS and JavaScript, with the EVO transport from WebTILP. No account,
application server or upload of calculator contents is needed. The user requested
Cloudflare Worker hosting connected to GitHub on their existing connerglover.com
domain; the GitHub Actions release workflow deploys that Worker. Main
contains source; a successful release build publishes the generated pages branch.
The site is cas.connerglover.com; local use remains available. See
docs/HOSTING.md and docs/STATUS.md for deployment status.

## Users

Students with a TI-84 EVO who are new to MicroCAS: the website has to win them over
first, then install. The current package
has 39 compiled library packs and one Python launcher, and replaces a v1 install
of 236 libraries. Selecting their destinations manually is difficult, and
sending all files to RAM produces a memory error on the user's calculator.

## Product Purpose

Show a student in seconds that their calculator can give exact answers with the
working, using real typed lines, answers and figures. Then:

Connect a calculator in the browser and install the complete, verified MicroCAS
package with one explicit installation action and visible progress: compiled
libraries in archive, the source launcher CAS in RAM.

## Operating Context

USB data cable, a compatible desktop browser, calculator powered on. The user
explicitly requested WebTILP from adriweb/tilibs and cited CalcPlex's direct
browser transfer experience. Browser permission still requires a user gesture.

## Capabilities and Constraints

- Preserve all v1 features: compiled companions in archive, the launcher in RAM.
- Validate package integrity before transfer; report interruption and retry.
- Do not remove unrelated calculator content or change calculator firmware.
- Physical EVO transfer and execution have not been verified by this agent.
- The repository is public. The user authorized publishing the built installer
  and attaching a subdomain in Cloudflare. Publish only the website output,
  including the calculator download and required corresponding-source archives.
- Accessibility: semantic controls, visible focus, status announcements,
  responsive layout and reduced-motion support (implementation requirements).

## Brand Commitments

Name: MicroCAS (the repository keeps the name cas-evo). Clear, direct language.
The website persuades and installs in one page; CalcPlex is a functional reference, not a request to copy its identity.

## Evidence on Hand

docs/STATUS.md records the verified calculator package, GitHub build and memory
checks. docs/INSTALL.md describes current transfer and launch steps. The new
web installer must distinguish completed browser/protocol tests from physical
calculator validation. No customer, usage or reliability claims are supplied.
