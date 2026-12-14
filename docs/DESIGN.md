# Design notes

Internal documentation for the profile. GitHub shows only `README.md` on the profile page.

## Concept: a drawing set with live instruments

The profile is presented as an **engineering drawing set**. Each section is a numbered sheet with drawing-zone ticks, a title block and a revision stamp. The live parts sit inside that frame: streaming signals, detections and pipeline flow.

The format does three jobs:

1. **Identity.** The name is plotted rather than typeset, in a custom monoline alphabet drawn on a 100-unit grid. The same lettering titles every sheet, and the `CD` monogram (a D whose counter holds a rotating C, read as both lens and radar sweep) closes the set.
2. **Honesty.** Engineering title blocks already have fields for this. `DATA: synthetic · illustrative`, `SCENE: conceptual · not model output` and `SCALE: NTS` (not to scale) state plainly what each figure is, as part of the design rather than a footnote.
3. **Maintainability.** A sheet is a slot. When a project produces real output, it replaces the illustrative figure inside the same frame.

### Alternatives considered

| Concept | Strength | Why it was not chosen |
| :-- | :-- | :-- |
| Control-room dashboard (dense HUD panels, live counters) | Immediate visual impact | Reads as a fictional company and suggests a maturity the projects do not have yet. Most HUD dashboards also look alike. |
| Generative identity (flow fields and particle portraits derived from the name) | Original and beautiful | Says little about engineering, so a recruiter can't decode it in ten seconds. |
| **Drawing set with live instruments** (chosen) | Precise, Scandinavian-restrained and honest by construction. It also scales as projects mature. | — |

The chosen direction borrows one idea from the generative concept: the hero band, where noisy samples pass a validation gate, settle onto a modelled signal and route through a service graph. In one image, it summarises the theme of both projects: raw signal to running system.

## Visual system

| Token | Dark | Light | Use |
| :-- | :-- | :-- | :-- |
| `bg` | `#0B0E13` | `#F7F5F0` | Sheet ground. Light mode is warm drafting paper, not pure white. |
| `ink` | `#ECE9E2` | `#15181D` | Lettering, primary strokes and text |
| `mute` | `#959CA7` | `#565C66` | Secondary text (≥ 4.5:1 contrast on `bg`) |
| `faint` | `#5E6672` | `#878C94` | Decorative micro-labels only (about 3:1) |
| `sig` | `#9CC6E6` | `#285A86` | Data and model layer: streams, envelopes, detections |
| `acc` | `#FF5C1F` | `#B83C0A` | Attention only: anomalies, candidates, status, disclaimers (≥ 4.5:1 on sheet and panel) |

- **Type.** The name and sheet titles use custom monoline lettering (vector paths). Labels use the system monospace stack, and prose uses the system sans stack. Web fonts are impossible: GitHub's SVG CSP blocks them.
- **Motion rules.** Motion must explain something: data flowing, a cursor tracking, a scan revealing. Loops are slow (9–64 s), nothing flashes, and draw-in animations run once.
- **Static fallback.** Every animated element's un-animated state is the finished drawing. `prefers-reduced-motion: reduce` disables all animation and leaves a complete, intentional sheet.
- **Theme.** Each asset exists as `*-dark.svg` and `*-light.svg`, and the README chooses between them with `<picture>` and `prefers-color-scheme`. Every sheet paints its own background, so a mismatched theme still renders legibly.

## What GitHub supports, and how the assets use it

Verified against GitHub's response headers and its Markdown API (`python scripts/preview.py --github`):

- Repository SVGs are served with `Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; sandbox`. Inline `<style>`, CSS keyframes and SMIL work. Scripts, web fonts, external images and `@import` do not.
- SVGs embedded with `<img>` never run JavaScript and are not interactive, so hover states and links inside them do nothing.
- The Markdown sanitizer keeps `<picture>`, `<source media>`, `<img width alt>`, `<sub>`, `<b>`, `<br>` and tables, and strips `style` attributes from README HTML.

Known limitations and uncertainties:

- **System fonts vary by OS.** Mono and sans labels render in SF Mono or SF Pro on macOS, Consolas or Segoe UI on Windows, and DejaVu or Liberation on Linux. Layouts leave room for wider fonts, but small shifts are expected. The lettering is pure geometry and identical everywhere.
- **GitHub Mobile.** Support for `<picture>` source switching is not guaranteed; the app may show the light fallback in every theme. Because every sheet paints its own background, this stays legible.
- **Safari.** `pathLength`-based draw-in animations and CSS transforms on SVG elements are supported in current Safari but were not tested here. Only Chromium was available.
- **Animation restarts.** Animations restart whenever an image is re-fetched (theme change, reload). GitHub may also cache images through its CDN for a while after a push.
- **Small screens.** At about 390 px wide, sheet micro-labels become decorative. Every fact they carry is also in the README text or alt text.

## Repository structure

```text
README.md                  Profile (rendered by GitHub)
assets/                    Generated SVGs, one dark and one light variant each. Do not edit by hand
scripts/build_assets.py    Builds every asset
scripts/sheets/common.py   Palette, lettering, monogram, frame, title block
scripts/sheets/hero.py     Sheet 00: name and signal → structure → system band
scripts/sheets/tickradar.py  Sheet 01: pipeline, synthetic stream, event log
scripts/sheets/aeris.py    Sheet 02: conceptual drone view and perception pipeline
scripts/sheets/toolkit.py  Sheet 03 toolkit data (TOOLKIT), footer and rule
scripts/validate.py        Static checks (run before every commit)
scripts/preview.py         Builds preview/index.html (git-ignored)
docs/drafts/cyclesense.md  Unpublished project section
```

## Workflow

```powershell
python scripts/build_assets.py      # regenerate assets/ (deterministic, so diffs stay clean)
python scripts/validate.py          # SVG safety, references, alt text, disclaimers
python scripts/preview.py           # or --github for GitHub's own renderer
python -m http.server 8000          # then open http://localhost:8000/preview/
```

Only the Python 3.10+ standard library is required. The preview toolbar's theme and width toggles are **preview-only**. On GitHub, the theme comes from the viewer's settings.

`validate.py` enforces a number of rules. Illustrative sheets must contain a visible disclaimer. The README must not contain unpublished or excluded project names, placeholder text or unverified external links. Every non-decorative image needs alt text, and every SVG must have a title, a description and a reduced-motion fallback.

## Replacing illustrations with real output

The sheets are built so that real material can drop in without a redesign.

| When this exists | Do this |
| :-- | :-- |
| A public repository | Link the project heading in the README (e.g. `### 01 — [TickRadar](https://github.com/Chri1607/…)`) and remove "the repository is not public yet". Add the URL to the allow-list in `validate.py`. |
| Real TickRadar data or screenshots | Replace `_series()` in `tickradar.py` with exported real values (keep the causal rolling z-score so flags stay computed), or put a screenshot below the sheet. Change the title-block `DATA` cell from `synthetic · illustrative` to the real source, and update `DISCLAIMERS` in `validate.py`. |
| Real AERIS detections | Put an exported frame, or a short optimised GIF or MP4 link, under the sheet. Change `SCENE` to describe the real data and model version. Never present the line drawing as output. |
| Tests, benchmarks or verified metrics | Add one line under the project's status, stating what was measured, on which data and at which commit. Avoid progress bars. |
| Architecture diagrams or a case study | Link them from the project paragraph. A new sheet can reuse `frame`, `sheet_header` and `title_block` from `common.py`. |
| A changed skill level | Edit `TOOLKIT` in `toolkit.py`. The README alt text must match `toolkit.describe()`. |

After any change, bump `REV` in `common.py`, rebuild, validate and preview.

## Adding CycleSense Copenhagen later

The draft lives in [`drafts/cyclesense.md`](drafts/cyclesense.md). It is intentionally absent from the README, and `validate.py` fails if the name appears there. When attribution, your individual contribution and the repository link are confirmed:

1. Remove `cyclesense` from `FORBIDDEN_IN_README` in `validate.py`.
2. Paste the section after AERIS, as a secondary project with a smaller heading and no sheet.
3. Optional: if it deserves a sheet, add `scripts/sheets/cyclesense.py`, register it in `build_assets.py` and increase `SHEET_COUNT`.

## Personal information still missing

- Verified contact links (LinkedIn, email, personal site). A commented slot is ready near the end of `README.md`.
- Confirmation of the toolkit classification in `TOOLKIT`. The defaults are conservative guesses.
- Public repository links for TickRadar and AERIS, when they are ready.
- CycleSense attribution, your contribution and the repository link.

## Manual review checklist

- [ ] Every factual statement is accurate: degree names, DTU, CBS role and BSc title.
- [ ] Toolkit status matches reality. Edit `TOOLKIT`, rebuild, and update the README alt text.
- [ ] The project paragraphs describe intent, not completed features.
- [ ] `python scripts/validate.py` passes.
- [ ] The preview looks right in dark, light and Mobile 390 modes.
- [ ] After pushing, check github.com/Chri1607 in both GitHub themes and on a phone.
- [ ] No contact links appear until they are verified.
