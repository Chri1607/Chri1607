# Profile notes

Short notes for maintaining the profile. GitHub only shows `README.md`.

## Design

One strong element, the animated banner. Everything else is plain Markdown.

- **Banner.** Deep navy with a slowly flowing ribbon of fine lines. The palette is navy, white, electric blue, with cyan and violet accents. A light version uses white and soft blue.
- **Two layouts.** A wide banner (900 x 200, about 180 px tall on desktop) and a compact one for phones (480 x 220), so the type stays large on small screens. The README picks one with `<picture>` media queries.
- **Motion.** CSS only, slow, no flashing. The ribbon drifts one wavelength and loops without a seam. A few light pulses travel along single lines, a few particles twinkle, and the text fades in once. With reduced motion the banner is a still image.
- **Type.** System font stack, bold name. GitHub blocks web fonts inside SVGs, so exact glyph shapes depend on the viewer's OS. The text is stretched to a fixed width, so the layout stays the same.
- **Stack badges.** Brand-coloured shields.io badges (logos from Simple Icons), downloaded once and stored in `assets/stack/`. The README does not call any external service. AWS has no logo in current Simple Icons, so its logo comes from an older release.

## Files

```text
README.md                       The profile
assets/banner-{dark,light}.svg         Wide banner
assets/banner-mobile-{dark,light}.svg  Phone banner
assets/stack/*.svg              Stack badges (downloaded, committed)
assets/projects/                TickRadar and AERIS sheets, unused for now
scripts/banner.py               Banner generator
scripts/build_assets.py         Builds the banners and the project sheets
scripts/fetch_stack_badges.py   Downloads the badges (run only to change them)
scripts/validate.py             Checks (run before every commit)
scripts/preview.py              Builds preview/index.html (git-ignored)
scripts/sheets/                 Generators for the project sheets
docs/drafts/cyclesense.md       Unpublished project text
```

## Workflow

```powershell
python scripts/build_assets.py     # banners and project sheets
python scripts/validate.py         # must print OK
python scripts/preview.py          # then: python -m http.server 8000
                                   # open http://localhost:8000/preview/
```

Only the Python standard library is needed. In the preview, the Dark/Light and Mobile buttons are preview-only. On GitHub the theme follows the visitor's settings, and the phone banner is chosen by viewport width (600 px or less).

`validate.py` checks that SVGs are valid and safe, the light and dark pairs exist, the banner is 160 to 210 px tall at README width, all paths exist, images have alt text, there are no external links, no em dashes, no more than 120 visible words, the signature sentence is present, and that CycleSense and RIFT are not in the README.

## Project sheets

`assets/projects/` holds the TickRadar and AERIS sheets from the first version. They are labelled `SYNTHETIC DATA` and `NOT MODEL OUTPUT`, and are meant for the READMEs of those repositories once they are public. Copy the SVGs there, or rebuild them from `scripts/sheets/`. Their styling (drawing-sheet look) is separate from the profile and can be restyled. Replace the synthetic content with real output when it exists.

## Changing the content

| Change | Where |
| :-- | :-- |
| Text on the banner | `scripts/banner.py` (name, tagline and the subtitle line in `LAYOUTS`), then rebuild. Keep `validate.py` in sync. |
| Add or remove a stack badge | Edit `BADGES` in `scripts/fetch_stack_badges.py`, run it, then edit the README. |
| Add a contact link | Replace the comment at the end of `README.md`. Add the URL to the allowed links in `validate.py`. |
| Show the projects again | The profile relies on pinned repositories. If you want text, keep it to one line per project and link only public repositories. |
| Add CycleSense | See `docs/drafts/cyclesense.md`. Remove `cyclesense` from `FORBIDDEN_IN_README` in `validate.py`. |

## GitHub limits

- Repository SVGs are served with a strict CSP. Inline CSS animation works. Scripts, web fonts and external resources do not.
- SVGs inside `<img>` are not interactive.
- Animations restart when an image is reloaded. GitHub may cache images for a while after a push.
- Mobile app: `<picture>` source selection is not guaranteed. The fallback image is the light wide banner.
- Safari and Firefox were not tested. Only Chrome was available.
- The badges embed their logos as data URIs. This works inside `<img>`, not when an SVG is opened directly.

## Still missing

- Verified contact links (LinkedIn, email, website).
- Public repository links for TickRadar and AERIS (pin them on GitHub).
- CycleSense: attribution, your contribution, repository link.
- Your check of the stack, and of the "Currently exploring" line.
