# Optical Planet

Optical Planet is an eyewear showroom in Jodhpur. The site includes a frame catalogue, a saved shortlist with WhatsApp enquiries, a size finder, and interactive vision and lens guides.

## Local preview

Run `python -m http.server 8000` from the repository root and open [the showroom](http://localhost:8000/). The checked-in HTML, CSS, JavaScript, fonts, and images are ready to serve from a static host.

## Editing the site

Edit the styles in `css/` and browser interactions in `js/`. The page generator, frame definitions, and templates are in `tools/`. After changing them, rebuild from the repository root.

```sh
python -m pip install -r tools/requirements.txt
python tools/compose.py
```

Photography sources and licences are listed in [Photo credits](credits.html).
