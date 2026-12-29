# Contributing

## Report a fit

[Open a fit report](https://github.com/wardriven/iphone-duo-apple-case-screen-protector/issues/new?template=fit-report.yml) for a successful fit or a problem. Include the case, outline, paper or film, scale readings and the location of any contact. A measurement in millimetres helps more than a photo alone.

## Work on the patterns

The [reference folder](assets/references/) documents the dimensions and their sources. The cut paths live in [tools/generate.py](tools/generate.py). Coordinates are in millimetres with the hinge on the left. The website illustration is for orientation only.

Use Python 3.10 or newer in a virtual environment. From the repository root, run

```sh
python -m pip install -r requirements.txt
python tools/generate.py
python tools/check_templates.py
```

The generator writes both PDFs and both cutter SVGs. The test checks the paper sizes, calibration rulers, cut dimensions, direction, metadata and agreement between the PDF and SVG paths. It cannot check a physical fit.

- Keep the existing A and B geometry stable unless you have evidence for a correction. Document any change to measured sizes or corner curves.
- Regenerate all four files, inspect both sheets at 100%, and update the diagram, table, guide and site if a dimension changes.
- To preview the static page, run `python -m http.server 8000 --bind 127.0.0.1` here and open [the local page](http://127.0.0.1:8000/). Check the four downloads on a phone-sized viewport.
- Link to original manufacturer pages. Only contribute material you can share under the [project licenses](LICENSE.md).
