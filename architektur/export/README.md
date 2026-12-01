# Export: draw.io and Visio

- `Cloud-Data-Platform-Architecture.drawio` and `.vsdx`, five pages each: Overview (current, target), On-Premises (current, target), Cloud

Both files are generated from `../cloud-data-platform-vision.html`, so they always match the web poster.

## Regenerate

```bash
cd architektur
python export/tools/views.py                                            # sub views from the poster
node export/tools/extract.js export/tools/pages.json export/build       # reads geometry, texts, logos
python export/tools/build.py <folder with an unpacked Visio template .vsdx>
```

`extract.js` needs Playwright with Chromium; `build.py` needs Python 3.
