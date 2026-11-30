from html import escape
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image, ImageOps

from frames import by_key, display_order, model_url
from customer_care import CONTACT_LENS_PHOTO


SITE = 'https://iam-roushankumar.github.io/Optical-Planet/'
SHOP_ID = SITE + '#shop'
SITE_ID = SITE + '#website'

PAGE_NAMES = {
    'try-on.html': 'Virtual try-on',
    'catalogue.html': 'Frame catalogue',
    'eye-test.html': 'Eye tests',
    'eye-care.html': 'Eye care',
    'contact-lenses.html': 'Contact lenses',
    'guide.html': 'Fitting guide',
    'gallery.html': 'Gallery',
}

# Photographs already shown on the corresponding shop or guide pages.
SHOP_PHOTO = ('images/store/basni-entrance.webp', 'The Optical Planet sign above the Basni shop entrance')
PREVIEWS = {
    'try-on.html': ('images/catalogue/tr90-9519.webp', 'Front view of the TR90 9519 optical frame'),
    'index.html': SHOP_PHOTO,
    'eye-test.html': SHOP_PHOTO,
    'eye-care.html': ('images/studio/lab-lake.webp', 'Mountain peaks reflected in a lake'),
    'contact-lenses.html': CONTACT_LENS_PHOTO,
    'guide.html': ('images/studio/lab-desk.webp', 'Laptop on a desk beside a plant'),
    'catalogue.html': ('images/catalogue/montblanc-0254.webp', 'Montblanc 0254 sunglasses from the frame catalogue'),
    'gallery.html': ('images/studio/optical-still.webp', 'Two pairs of optical frames in the eyewear gallery'),
    'credits.html': ('images/studio/optical-still.webp', 'Still-life photograph of optical frames'),
}


def canonical(path):
    return SITE if path == 'index.html' else SITE + path


def make_preview(site, source):
    # Keep the entire frame or portrait in the preview shared by messaging apps.
    destination = Path('images/share') / (Path(source).stem + '.jpg')
    (site / destination).parent.mkdir(exist_ok=True)
    with Image.open(site / source) as image:
        preview = Image.new('RGB', (1200, 630), '#efece4')
        if source.startswith(('images/catalogue/', 'images/frames/', 'images/optimised/')):
            item = ImageOps.contain(image.convert('RGBA'), preview.size, Image.Resampling.LANCZOS)
            preview.paste(item, ((1200 - item.width) // 2, (630 - item.height) // 2), item)
        elif source == SHOP_PHOTO[0]:
            # The lettering is at the top of this portrait, above the glass doors.
            preview = ImageOps.fit(image.convert('RGB'), preview.size, Image.Resampling.LANCZOS, centering=(.5, .05))
        else:
            preview = ImageOps.fit(image.convert('RGB'), preview.size, Image.Resampling.LANCZOS)
        preview.save(site / destination, quality=85, optimize=True)
    return SITE + destination.as_posix()


def shop_entity(listing, map_url, profiles):
    return {
        **listing, '@id': SHOP_ID, 'url': SITE, 'telephone': '+919784329999',
        'image': SITE + SHOP_PHOTO[0], 'logo': SITE + 'images/optimised/photo-1.webp',
        'hasMap': map_url, 'sameAs': profiles,
        'geo': {'@type': 'GeoCoordinates', 'latitude': 26.225235, 'longitude': 73.0205278},
        'openingHoursSpecification': {
            '@type': 'OpeningHoursSpecification', 'opens': '10:00', 'closes': '21:00',
            'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
        },
    }


def page_head(site, path, title, description, business, model=None):
    url = canonical(path)
    page = {
        '@type': 'CollectionPage' if path in ('catalogue.html', 'gallery.html') else 'WebPage',
        '@id': url + '#webpage', 'url': url, 'name': title, 'description': description,
        'inLanguage': 'en-IN', 'isPartOf': {'@id': SITE_ID},
    }
    graph = [page]
    if model:
        source = 'images/catalogue/' + model['key'] + '.webp'
        alt = f"{model['colour']} {model['shape'].lower()} frame, {model['title']}"
    else:
        source, alt = PREVIEWS[path]
    if path == 'index.html':
        page['mainEntity'] = {'@id': SHOP_ID}
        graph.extend([business, {'@type': 'WebSite', '@id': SITE_ID, 'url': SITE,
                                 'name': 'Optical Planet', 'publisher': {'@id': SHOP_ID}}])
    if path == 'catalogue.html':
        items = [{'@type': 'ListItem', 'position': i, 'name': by_key[key]['title'],
                  'url': canonical(model_url(by_key[key]))} for i, key in enumerate(display_order, 1)]
        page['mainEntity'] = {'@type': 'ItemList', 'numberOfItems': len(items), 'itemListElement': items}
    if model:
        product = {
            '@type': 'Product', '@id': url + '#frame', 'url': url, 'name': model['title'],
            'model': model['code'], 'description': description, 'image': SITE + source,
            'color': model['colour'], 'category': 'Spectacle frames' if model['kind'] == 'Optical' else 'Sunglasses',
        }
        if 'size' in model:
            product['material'] = 'TR90'
            product['additionalProperty'] = [
                {'@type': 'PropertyValue', 'name': name, 'value': size, 'unitText': 'mm'}
                for name, size in zip(('Lens width', 'Bridge', 'Temple length'), model['size'])
            ]
        page['mainEntity'] = {'@id': product['@id']}
        graph.append(product)
    if path == 'eye-test.html':
        page['mainEntity'] = {'@type': 'Service', 'name': 'Spectacle power check in Basni, Jodhpur',
                              'provider': {'@id': SHOP_ID}, 'areaServed': 'Jodhpur'}
    if model or path in PAGE_NAMES:
        trail = [('Optical Planet', SITE)]
        if model:
            trail.append(('Frame catalogue', canonical('catalogue.html')))
        trail.append((model['title'] if model else PAGE_NAMES[path], url))
        page['breadcrumb'] = {
            '@type': 'BreadcrumbList',
            'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': name, 'item': href}
                                for i, (name, href) in enumerate(trail, 1)],
        }
    structured = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('<', r'\u003c')
    preview = make_preview(site, source)
    meta = {
        'og:type': 'website', 'og:site_name': 'Optical Planet', 'og:locale': 'en_IN',
        'og:title': title, 'og:description': description, 'og:url': url,
        'og:image': preview, 'og:image:alt': alt, 'og:image:type': 'image/jpeg',
        'og:image:width': '1200', 'og:image:height': '630',
    }
    tags = [f'<title>{escape(title)}</title>', f'<meta name="description" content="{escape(description, quote=True)}">',
            f'<link rel="canonical" href="{url}">',
            '<meta name="robots" content="max-image-preview:large">']
    tags.extend(f'<meta property="{key}" content="{escape(value, quote=True)}">' for key, value in meta.items())
    tags.extend(['<meta name="twitter:card" content="summary_large_image">',
                 f'<script type="application/ld+json">{structured}</script>'])
    return '\n  '.join(tags)


def write_sitemap(site, paths):
    sitemap = ET.Element('urlset', {'xmlns': 'http://www.sitemaps.org/schemas/sitemap/0.9',
                                    'xmlns:image': 'http://www.google.com/schemas/sitemap-image/1.1'})
    for path in paths:
        entry = ET.SubElement(sitemap, 'url')
        ET.SubElement(entry, 'loc').text = canonical(path)
        if path.startswith('frames/'):
            image = ET.SubElement(entry, 'image:image')
            ET.SubElement(image, 'image:loc').text = SITE + 'images/catalogue/' + Path(path).stem + '.webp'
    ET.indent(sitemap, space='  ')
    ET.ElementTree(sitemap).write(site / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
