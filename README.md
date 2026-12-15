# docs.corantic.com

The corantic docs: quickstart, guides, the console, the device, MCP and harness APIs, and the instrument reference.

## Layout

- `_src/pages/`: the pages, in Markdown with a short front matter block (`title`, `description`, optional `nav_title`).
- `_src/site.json`: the sidebar, header links and the `{{agent}}` / `{{console}}` placeholders used in examples.
- `_src/generate.py`: writes the instrument reference (every instrument at a glance) and the two cell pages from `_src/data/devices.json`, the lab's own `GET /devices` answer. The build stops if that file and the script's own tables (names, sensors, resets) disagree.
- `_src/img/console/`: console screenshots. Lab links are masked as `YOUR-LAB-TOKEN`.
- `_kit/`: the builder, styles and script, shared with integrations.corantic.com.
- Everything else at the top level is built output. Don't edit it by hand.

## Build

```bash
pip install markdown pygments pillow
python3 _kit/build.py
```

The build writes the pages, `search.json` (for the ⌘K search), `llms.txt`, `llms-full.txt`, a Markdown copy of every page (`/quickstart.md`), `sitemap.xml` and `404.html`, and lists them in `.built` so the next build can clear them. Commit the output: GitHub Pages serves this branch as it is (`.nojekyll`).

## Writing

- Callouts: `:::note`, `:::tip`, `:::warning`, closed with `:::`.
- Numbered steps: `:::steps`, with a `### Title` per step.
- Code tabs: `:::tabs` around fenced blocks that each have `title="…"`.
- Cards: `:::cards` with lines like `- [Title](/link/) Description`.
- An endpoint bar: `::endpoint POST {{agent}}/write`.

Never put a real lab link in a page or a screenshot.
