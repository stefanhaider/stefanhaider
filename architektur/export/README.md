# Export: draw.io and Visio

- `Cloud-Data-Platform-Architecture.drawio`: two pages, "Current state" and "Target with atvise"
- `Cloud-Data-Platform-Architecture.vsdx`: same two pages for Microsoft Visio

Both files are generated from `../cloud-data-platform-vision.html`, so they always match the web poster.

## Regenerate

```bash
cd architektur
node export/tools/extract.js cloud-data-platform-vision.html export/build   # reads geometry, texts, logos
python export/tools/build.py <folder with an unpacked Visio template .vsdx>
```

`extract.js` needs Playwright with Chromium; `build.py` needs Python 3.
