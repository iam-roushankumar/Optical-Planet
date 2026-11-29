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

The virtual fitting room processes camera frames and photos in the visitor's browser. The bundled detector and tiny eye-landmark model come from [face-api.js 0.22.2](https://github.com/justadudewhohacks/face-api.js/tree/8609b25a15f417398a4d2b95dc91985cd1e0c0c3) and load when a visitor starts a preview. The distribution includes its [MIT licence](vendor/face-api/LICENSE). Frame overlays are generated from the catalogue photography by `tools/try_on.py`.
