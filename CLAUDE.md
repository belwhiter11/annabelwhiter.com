# annabelwhiter.com

Annabel Whiter's architecture portfolio. One static page, no build step, hosted on GitHub Pages
at https://annabelwhiter.com (domain registered at Porkbun). Repo: `belwhiter11/annabelwhiter.com`.

## Start here

Annabel owns this site and edits it by asking Claude in plain language, for example "add these Skyward drawings",
"change my bio" or "update the CV". When working on it:

1. Preview locally (see Preview) and check the change in the browser before publishing, at desktop and phone widths.
2. Publish by committing and pushing to `main`. The live site updates within a minute or two.
3. If `SITE` or `INFO` changed, reprint the CV PDF (see Updating the CV PDF) and commit it with the change.

The checklist at the bottom (Still to do) lists what she still needs to supply or confirm.

## Files

- `index.html`: the whole site: styles, content and script.
- `images/<project>/`: full images (2400px on the long edge). `images/<project>/thumbs/`: small copies for the grid.
- `cv.pdf`: the CV download, printed from the Info page.
- `tools/add-image.py`: prepares a new image (resize, sRGB, strip GPS, thumbnail; it never crops).
- `tools/check-images.py`: checks every image listed in `index.html` exists with its thumbnail.
- `tools/make-cv.sh`: reprints `cv.pdf` from the Info page.
- `logo.svg`: the hand-drawn house logo on its own (for email signatures, folios).
- `favicon.svg`, `favicon.ico`: the tab icon (the house on a white square, line thickened to read at 16px).
  `apple-touch-icon.png`: the icon for iPhone home screens and Safari bookmarks.
- `CNAME`: the custom domain for GitHub Pages. Keep it, or the domain stops working.
- `.nojekyll`, `robots.txt`, `sitemap.xml`: hosting and search engine housekeeping.
- `.claude/launch.json`: the preview server for Claude's browser.

## Editing content

All text and images come from the block marked `EDIT HERE` near the top of the `<script>` in `index.html`:

- `SITE`: name, role, email, Instagram, LinkedIn, the short bio and the acknowledgement of Country.
- `INFO`: the Info page (experience, education, awards, software, languages). Rows are `[when, what, where]`.
- `PROJECTS`: one entry per project, in the order shown. Fields:
  - `n`, `slug` (the web address, e.g. `#skyward`), `title`, `kind` (studio or subject, not shown on the site for now), `year`
  - `caption`: one plain line under the title (studio, tutors, place)
  - `provocation` (optional) and `body`: the project text, one string per paragraph
  - `images`: `["folder/file.jpg", "Caption"]` pairs. The first image is the cover. An empty list shows a "To come" tile.
  - Sections: a plain string in `images` (e.g. `"Castlemaine"`) starts a section, and the images after it belong to it.
    The project page gives each section a title slide, a heading in Thumbnails and a link in the side panel. Captions
    inside a section leave out its name ("Render", not "Castlemaine, render"); the Work grid adds it back.
    3 Dwellings for a Carpenter uses this for North Melbourne, Castlemaine and Lerderderg, sorted by her
    "Labelled Drawings" PDF. To show one image in several sections (the occupant detail is in all three), list it
    again in each; the Work grid shows it once.

Keep the voice plain and short. The site is meant to read like an architect's portfolio, not an interactive CV.
Captions are short and factual: "Ground floor plan", "Castlemaine, render", "Model".

## Adding images

Use the script (macOS only, it uses the built-in `sips`), once per image:

```bash
python3 tools/add-image.py "<source file>" <project-folder> <name>
```

- Project folders: `museum`, `dwellings`, `skyward`, `open-span`, `gentle-home`.
- Name: lower-case with hyphens, e.g. `ground-floor-plan`, `render-street`, `model-01`.
- Never crop or trim a drawing. Each one is composed on its page, so its white space and borders are part of it.
- It converts CMYK print files to sRGB, resizes to 2400px, and strips all metadata, including GPS location from
  phone photos. Then it prints the line to paste into the project's `images` list. Write a real caption there.

Order the images: renders and photos first (the first is the cover), then plans, sections and elevations, then
diagrams and models. Run `python3 tools/check-images.py` afterwards.

## Design notes

- Font: Newsreader (free, Google Fonts), set as `--serif`. It stands in for Tiempos Text (Klim, paid). If she buys
  the web licence, self-host the files and change `--serif`.
- Grid: works like kkap.au. Square cells with no gaps, and each image centred in a set shape: landscape 3:2 at 3/4 of
  the cell width, portrait 4:5 at 2/3, square at 1/2. Thumbnails are cropped to fill that shape, while project pages
  show every image whole. The S/M/L cell sizes are `CELL` in the script. `--lead` is the white space under the header.
- Logo: the house is traced from her sketch, stored as `LOGO` in the script. On the first visit of a session it draws
  itself in the middle of the screen, then settles into the top-right corner, opposite her name. To turn that off,
  delete the `intro();` line at the end of the script.
- Pages: `#` (Work grid or Slides), `#<slug>` (a project; `#<slug>/3` opens at image 3), `#info`.
  The old `#cv` and `#contact` links open Info, and the old `#index` link opens Work (the Index page was removed).
- Keep it plain: black on white, one typeface, no colour accents, no animation beyond the logo intro.

## Preview

```bash
python3 -m http.server 4317
```

Then open http://localhost:4317. `.claude/launch.json` has the same command for Claude's browser preview.
The logo intro plays once per browser session. To see it again, open the page in a new private window.

## Updating the CV PDF

After changing `SITE` or `INFO`:

```bash
zsh tools/make-cv.sh
```

It needs Google Chrome and should report 1 page. The print styles are under `@media print` in `index.html`.

## Publishing

Commit and push to `main`, and GitHub Pages publishes within a minute or two. Settings → Pages: deploy from `main`,
`/ (root)`, custom domain annabelwhiter.com, "Enforce HTTPS" ticked.

DNS at Porkbun for annabelwhiter.com (her Porkbun account):

- `A` records for `annabelwhiter.com`: 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153
- `CNAME` for `www`: `belwhiter11.github.io`
- Leave the `MX`, SPF `TXT` and `_acme-challenge` records alone. They run Porkbun's email forwarding and certificates.

The GitHub account `massimoacquaro` (who built the site) still has push access. She can remove it under
Settings → Collaborators.

## Still to do

- Check the image captions. Most were written from file names.
- Most Skyward drawings were cut from the group's A1 sheets (PDF). The three "Typical office" sheets are her own Module 04 Detailed Design, as whole pages. Swap in her own exports if she has better ones.
- Check spellings: Programa, Armagh, Lerderderg, Riddell.
