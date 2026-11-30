from html import escape
import re
from PIL import Image
from frames import by_key, card, display_order, enquiry, make_photos, model_url, models, photo, save_button
from catalogue_tools import catalogue_tools
from customer_care import care_entry, contact_lens_page, eye_care_page, eye_test_page, store_panel, supplies
from seo import page_head
from vision import power_preview, with_power_preview
from try_on import estimated_front_mm, make_overlays

def render_shop(stage, original, intro, finder, lab, brands, exam, archive, faq, visit, footer, dialog, dimensions, business, directions, credits):
    make_photos(original,stage)
    make_overlays(stage)
    model_folder = stage/'frames'
    model_folder.mkdir(exist_ok=True)
    header,hero = intro.split('<main id="main">',1)
    header = header.replace('<link rel="stylesheet" href="css/studio.css">','<link rel="stylesheet" href="css/studio.css">\n  <link rel="stylesheet" href="css/shop.css">')
    primary_nav = '''<a href="catalogue.html">Catalogue</a><a href="try-on.html">Virtual try-on</a><a href="guide.html">Fitting guide</a><a href="#vision-simulator">Vision simulator</a><a href="eye-care.html">Eye care</a><a href="gallery.html">Gallery</a>'''
    header = re.sub(r'(<nav class="masthead__nav"[^>]*>).*?(?=<div class="social-links)',lambda m:m[1]+'\n    '+primary_nav+'\n    ',header,flags=re.S)
    quick_visit = store_panel(business, directions)
    pages = []
    def page(path,title,description,body,active=None,script=None,extra='',model=None):
        head = header.replace('<!-- page metadata -->', page_head(stage,path,title,description,business,model))
        if path!='index.html':
            head = head.replace('href="#top" aria-label="Optical Planet home"','href="index.html" aria-label="Optical Planet home"').replace('href="#where-to-find-us"','href="index.html#where-to-find-us"').replace('href="#vision-simulator"','href="index.html#vision-simulator"')
        if active:
            head = head.replace('href="'+active+'">','href="'+active+'" aria-current="page">',1)
        if path in ('index.html', 'eye-care.html', 'eye-test.html', 'contact-lenses.html'):
            head = head.replace('</head>', '<link rel="stylesheet" href="css/care.css">\n</head>')
        if path == 'try-on.html':
            head = head.replace('</head>', '<link rel="stylesheet" href="css/try-on.css">\n</head>')
        scripts = '<script src="js/modern-app.js" defer></script>'
        if script:
            scripts += '<script src="js/'+script+'" defer></script>'
        if script in ('catalogue.js', 'try-on.js'):
            scripts += '<script src="js/shortlist.js" defer></script>'
        if path=='index.html':
            scripts += '<script src="js/shop.js" defer></script>'
        output = head+'<main id="main">'+body+'</main>'+footer+extra+quick_visit+scripts+'</body></html>'
        if path.startswith('frames/'):
            output = re.sub(r'(href|src)="(?!#|https?:|mailto:|tel:)([^"]+)"',r'\1="../\2"',output)
        output = re.sub(r'href="(\.\./)?index\.html(?=["#])', lambda m: 'href="' + (m[1] or './'), output)
        (stage/path).write_text(re.sub(r'<img\b[^>]*>',dimensions,output),encoding='utf-8')
        pages.append(path)

    feature=by_key['montblanc-0254']
    homepage_catalogue=f'''<section class="shop-section" id="catalogue" aria-labelledby="home-frames"><div class="shop-wrap">
    <div class="shop-heading"><div><p class="shop-overline">From the collection</p><h2 id="home-frames">The frame <em>catalogue.</em></h2></div>
    <a class="shop-button" href="catalogue.html">Browse all {len(models)} models <span aria-hidden="true">↗</span></a></div>
    <nav class="collection-links" aria-label="Shop departments"><a href="catalogue.html#type=Optical">Prescription glasses</a><a href="catalogue.html#type=Sun">Sunglasses</a><a href="#care-counter">Contacts &amp; care supplies</a></nav>
    <div class="shelf-layout"><a class="home-feature" href="{model_url(feature)}"><div class="feature-photo">{photo(feature)}</div>
    <div class="feature-caption"><div><p>Sun frames</p><h3>{feature['title']}</h3></div><span aria-hidden="true">↗</span></div></a>
    <div class="shelf-list">{''.join(card(by_key[k],True) for k in ['tr90-9519','tr90-9502','tom-ford-0278'])}</div></div>
    <a class="try-invite" href="try-on.html"><span class="portrait-example"><img src="images/studio/try-on-portrait-320.webp" width="320" height="269" loading="lazy" alt=""><img class="sample-overlay" src="images/try-on/tr90-9519.webp" loading="lazy" alt=""></span>
      <span><strong>Virtual <em>try-on.</em></strong><span>See the frames on your face with a camera or photo.</span></span><b aria-hidden="true">↗</b></a></div></section>'''
    desk = '''<section class="shop-section shop-desk" id="services" aria-labelledby="desk-title"><div class="shop-wrap desk-layout">
    <figure class="desk-photo"><img src="images/optimised/photo-13.webp" width="960" height="1280" loading="lazy" alt="Transparent optical frame with orange temples held up at the shop counter"><img class="desk-inset" src="images/optimised/photo-7.webp" width="1200" height="1200" loading="lazy" alt="Rimless glasses with an Optical Planet case and lens-care cloth"></figure>
    <div class="desk-copy"><p class="shop-overline">In-store services</p><h2 id="desk-title">At the <em>fitting desk.</em></h2>
    <a href="guide.html#fitting-chart"><div><h3>Frame fitting</h3><p>Explore shapes, then try the bridge and temple fit in person.</p></div><span aria-hidden="true">↗</span></a>
    <a href="eye-test.html"><div><h3>Eye testing</h3><p>See what to bring and enquire about a time with the shop.</p></div><span aria-hidden="true">↗</span></a>
    <a href="guide.html#lens-lab"><div><h3>Prescription lenses</h3><p>Compare lens effects and explore ZEISS lenses and Crizal coatings.</p></div><span aria-hidden="true">↗</span></a></div></div></section>'''
    utility = '''<div class="store-strip"><div class="shop-wrap"><a href="#where-to-find-us"><i aria-hidden="true"></i> Basni, Jodhpur <span aria-hidden="true">↘</span></a><span>Open daily · 10 am – 9 pm</span><a href="https://wa.me/919784329999">Ask the shop <span aria-hidden="true">↗</span></a></div></div>'''
    visit = visit.replace('class="section visit"','class="section visit store-address"').replace('Visit Optical Planet','The Jodhpur store').replace('See you in<br><em>Jodhpur.</em>','Visit <em>Optical Planet.</em>').replace('Enquire on WhatsApp','Message the store')
    visit = re.sub(r'(<div class="visit-cta"><a class="cover__cta" href=")[^"]+',r'\1https://wa.me/919784329999',visit)
    visit = visit.replace('href="https://wa.me/919784329999">+91 97843 29999','href="tel:+919784329999">+91 97843 29999')
    visit = visit.replace('<div class="visit-cta">','<p class="store-note">Bring your current glasses or a frame reference. We can check sizes and colours with you before you travel.</p><div class="visit-cta">')
    widget = power_preview(exam)
    home_lab = re.sub(r'<div class="col-text section__head">.*?</div>','',lab,count=1,flags=re.S)
    home_lab = home_lab.replace('id="lens-lab" aria-labelledby="lab-h"','id="home-lens-effects" aria-label="Lens effects"')
    simulator = '''<section class="shop-section simulator-section" id="vision-simulator" aria-labelledby="vision-title"><div class="shop-wrap">
        <div class="vision-heading"><h2 id="vision-title">Vision <em>simulator.</em></h2><p>Change the lens power and compare the distance view with the reading card up close.</p></div>''' + widget + '''
        <details class="home-lenses"><summary>Compare polarised, anti-glare and blue-cut lenses</summary>''' + home_lab + '''</details></div></section>'''
    page('index.html','Optical Shop in Basni, Jodhpur | Optical Planet','Find prescription glasses, sunglasses, contact lenses and eye tests at Optical Planet on Madhuban Main Road, Basni, Jodhpur. Open daily from 10 am to 9 pm.',hero+utility+homepage_catalogue+supplies+simulator+care_entry+desk+visit,script='studio.js')
    page('eye-care.html','Eye Care for Screen Work & Daily Life | Optical Planet','Set up a comfortable screen, try the 20-20-20 break timer and learn how to care for glasses and contact lenses. Find routines for study, driving and outdoor work.',eye_care_page(),'eye-care.html','care.js')
    page('eye-test.html','Eye Test for Spectacle Power in Basni, Jodhpur | Optical Planet','Plan a spectacle power check on Madhuban Main Road in Basni, Jodhpur. See what to bring and ask the shop on WhatsApp to confirm an eye test time and fee.',eye_test_page(directions),script='care.js')
    page('contact-lenses.html','Contact Lenses in Basni, Jodhpur | Optical Planet','Trying contact lenses or replacing a box? Find out what to bring for a fitting and ask the Basni shop about your prescribed lenses, pack size and price.',contact_lens_page(directions))

    crumbs = '<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span aria-hidden="true">/</span>'
    def page_intro(name,title,description,photo):
        with Image.open(stage / 'images/studio' / (photo+'.webp')) as image:
            width, height = image.size
        return f'''<div class="page-intro intro-{photo}"><div class="shop-wrap">{crumbs}<span>{name}</span></nav>
          <h1>{title}</h1><p>{description}</p><div class="intro-photo"><img src="images/studio/{photo}.webp" width="{width}" height="{height}" alt=""></div></div></div>'''
    options = ''.join('<option>'+escape(shape)+'</option>' for shape in sorted({m['shape'] for m in models}))
    filters = '''<div class="category-anchor" id="type=Optical"></div><div class="category-anchor" id="type=Sun"></div>
        <div class="catalogue-filters" hidden><label class="frame-search"><i aria-hidden="true"></i>
        <input id="frame-query" type="search" aria-label="Search frames by model, colour or shape" placeholder="Search model, colour or shape" maxlength="100" autocomplete="off" enterkeyhint="search"></label>
        <div class="kind-tabs" role="group" aria-label="Frame category">'''+''.join(
        f'<button type="button" data-filter-kind="{kind}" aria-pressed="{"true" if kind=="All" else "false"}">{label}</button>'
        for kind,label in [('All','All frames'),('Optical','Optical'),('Sun','Sunglasses')])+'''</div>
        <label class="shape-filter">Shape <select id="frame-shape"><option value="">All shapes</option>'''+options+'''</select></label>
        <div class="filter-summary"><p id="frame-count" role="status">12 models</p>
        <button type="button" class="reset-filters" hidden>Clear filters</button></div></div>'''
    catalogue = page_intro('Catalogue','Frame <em>catalogue.</em>','Compare sizes and save frames to try in Basni, Jodhpur. <span class="catalogue-departments"><a href="try-on.html">Virtual try-on ↗</a><a href="contact-lenses.html">Contact lenses ↗</a><a class="catalogue-care-link" href="index.html#care-counter">Cleaning kits and wipes ↗</a></span>','optical-still')
    active_size = '<div id="size-result" tabindex="-1" hidden><span></span><button type="button">Clear size</button></div>'
    catalogue += '<section class="shop-wrap catalogue-body" aria-label="Frame models">'+catalogue_tools()+active_size+filters+'<div class="catalogue-grid">'+''.join(card(by_key[k]) for k in display_order)+'</div><div id="empty-models" hidden><p>No frames match this combination.</p><button type="button" class="shop-button">Show all frames</button> <a class="text-link" id="missing-frame" href="https://wa.me/919784329999" target="_blank" rel="noopener">Ask the shop about a frame ↗</a></div></section>'
    page('catalogue.html','Spectacle Frames & Sunglasses in Jodhpur | Optical Planet','Browse TR90 spectacle frames and sunglasses, compare frame measurements and save a shortlist. Ask Optical Planet in Basni, Jodhpur which pairs you can try on.',catalogue,'catalogue.html','catalogue.js')
    frame_options = []
    for key in display_order:
        model = by_key[key]
        size = ' '.join(map(str, model.get('size', ())))
        front_mm = estimated_front_mm(model)
        front_attr = f' data-estimated-front-mm="{front_mm:.1f}"' if front_mm is not None else ''
        frame_options.append(f'''<option value="{key}" data-kind="{model['kind']}" data-size="{size}"{front_attr}
            data-colour="{escape(model['colour'], quote=True)}" data-shape="{escape(model['shape'], quote=True)}">{escape(model['title'])}</option>''')
    fitting_room = (original / 'tools/templates/try-on.html').read_text(encoding='utf-8')
    page('try-on.html', 'Virtual Frame Try-On | Optical Planet', 'Try optical frames and sunglasses on your face using a camera or photo. Compare catalogue models privately on your device.',
         fitting_room.replace('FRAME_OPTIONS', ''.join(frame_options)).replace('FRAME_KEYS', ' '.join(display_order)).replace('SAVE_BUTTON', save_button(by_key[display_order[0]])), active='try-on.html', script='try-on.js')
    for m in models:
        optical = m['kind']=='Optical'
        materials = 'TR90' if optical else 'Sun frame'
        sizes = ''
        if optical:
            sizes = '<h2 class="spec-heading">Frame dimensions</h2><dl class="size-table">'+''.join(f'<div><dt>{label}</dt><dd>{n} <small>mm</small></dd></div>' for label,n in zip(('Lens width','Bridge','Temple'),m['size']))+'</dl>'
        sheets = []
        for n in m['photos']:
            src = f'images/optimised/photo-{n}.webp'
            label = 'Colourway sheet' if optical else 'Blue / amber sheet' if n==11 else 'Black frame sheet' if n==10 else 'Original frame sheet'
            sheets.append(f'<a href="{src}" target="_blank" rel="noopener"><img src="{src}" loading="lazy" alt="Supplier sheet for {m["title"]}"><span>{label} ↗</span></a>')
        sources = '<details class="model-sheets"><summary>View catalogue sheets</summary><div class="sheet-previews">'+''.join(sheets)+'</div></details>'
        colours = 'Blue / amber and black' if m['key']=='montblanc-0254' else m['colour']
        related = ('<a href="catalogue.html#size=' + '-'.join(map(str, m['size'])) + '">Compare frames by size</a>'
                   if optical else '<a href="catalogue.html#type=Sun">Browse other sunglasses</a>')
        views = ''
        if 'angle_file' in m:
            views = f'''<div class="model-angles" role="group" aria-label="Frame angle">
            <button type="button" aria-pressed="true" data-photo-file="{m['key']}.webp">Front</button>
            <button type="button" aria-pressed="false" data-photo-file="{m['angle_file']}" data-photo-alt="{escape(m['title']+' viewed at a three-quarter angle',quote=True)}" data-width="{m['angle_width']}" data-height="{m['angle_height']}">Angled</button></div>'''
        others = [by_key[k] for k in display_order if k != m['key'] and by_key[k]['kind'] == m['kind']]
        if optical:
            others.sort(key=lambda other: (other['shape'] != m['shape'], sum(abs(a-b) for a,b in zip(other['size'], m['size']))))
        more_frames = ''.join(card(other, shelf=True) for other in others[:2])
        section = f'''<div class="shop-wrap model-page">{crumbs}<a href="catalogue.html">Catalogue</a><span aria-hidden="true">/</span><span>{m['title']}</span></nav>
        <div class="model-spread"><header class="model-heading">
        <p class="shop-overline">{'Optical frames' if optical else 'Sunglasses'}</p><h1>{m['title']}</h1><p class="model-shape">{m['shape']} · {colours}</p></header>
        <div class="model-viewer"><figure class="model-visual {'optical-image' if optical else 'sun-image'}">{photo(m,True)}
        <span class="loupe-layer" hidden aria-hidden="true"><span class="loupe-photo"></span></span></figure>
        <div class="model-photo-tools" hidden>{views}<button type="button" class="loupe-toggle" aria-pressed="false" aria-describedby="loupe-help"><i aria-hidden="true"></i>Magnify</button></div>
        <p id="loupe-help" role="status"></p><a class="shop-button filled model-try-link" href="try-on.html?frame={m['key']}">Try on my face <span aria-hidden="true">↗</span></a></div><section class="model-copy" aria-label="Frame details">
        <dl class="facts"><div><dt>Model reference</dt><dd>{m['code']}</dd></div><div><dt>{'Material' if optical else 'Collection'}</dt><dd>{materials}</dd></div></dl>{sizes}
        <a class="shop-button filled" href="{enquiry(m)}" target="_blank" rel="noopener">Ask about this frame <span aria-hidden="true">↗</span></a>
        <div class="model-shortlist" data-model-keys="{' '.join(display_order)}" hidden>{save_button(m)}<a href="catalogue.html#shortlist">My shortlist (<span data-saved-count>0</span>)</a></div>
        <p class="model-note">Ask the Basni, Jodhpur shop about colours, availability and fitting. {related}</p>
        {sources}</section></div>
        <section class="related-models" aria-labelledby="more-models"><h2 id="more-models">More <em>{'optical frames' if optical else 'sunglasses'}.</em></h2><div>{more_frames}</div></section>
        <div class="model-bottom"><a class="text-link" data-back-results href="catalogue.html">← Back to catalogue</a><a class="text-link" href="index.html#where-to-find-us">Visit the store ↗</a></div></div>'''
        kind = 'Spectacle Frame' if optical else 'Sunglasses'
        title = f"{m['title']} {m['shape']} {kind} | Optical Planet"
        if optical:
            lens, bridge, temple = m['size']
            description = (f"{m['title']} in {colours.lower()} has a {m['shape'].lower()} shape, "
                           f"{lens} mm lenses, a {bridge} mm bridge and {temple} mm temples. Ask about a fitting in Basni, Jodhpur.")
        else:
            description = (f"View {m['title']} {m['shape'].lower()} sunglasses in {colours.lower()}. "
                           "See the frame photos and ask Optical Planet in Basni, Jodhpur about trying a pair.")
        page(model_url(m),title,description,section,'catalogue.html','catalogue.js',model=m)

    exam = exam.replace('href="#request"', 'href="eye-test.html"')
    exam = with_power_preview(exam,widget)
    topics=[('fitting-chart','Frame fitting',finder),('lens-lab','Lens comparison',lab),('two-names','ZEISS &amp; Crizal',brands),('examination','Eye tests',exam),('marginalia','Common questions',faq)]
    guide=page_intro('Fitting guide','The fitting <em>guide.</em>','Choose a topic to explore frame fit, prescription lenses or your next eye test.','fitting-portrait')
    guide += '<div class="shop-wrap guide-layout"><nav class="guide-menu" aria-label="Guide topics">'+''.join(f'<a href="#{key}">{label}<span aria-hidden="true">↗</span></a>' for key,label,_ in topics)+'</nav>'
    guide += '<div class="guide-panels">'+''.join(block.replace('href="#request"','href="index.html#request"') for _,_,block in topics)+'</div></div>'
    page('guide.html','Glasses Fitting & Prescription Lens Guide | Optical Planet','Find a frame shape, check your glasses fit and compare polarised lenses and anti-glare coatings. Explore ZEISS lenses and Crizal coatings at Optical Planet.',guide,'guide.html','shop.js')
    def gallery_category(match):
        article = match[0]
        if any(name in article for name in ('editorial/portrait-optical.jpg','editorial/optical-refraction.jpg')):
            article = article.replace('data-category="Sunglasses"','data-category="Eyeglasses"').replace('>Sunglasses<','>Eyeglasses<')
        return article
    archive = re.sub(r'<article\b.*?</article>',gallery_category,archive,flags=re.S)
    gallery=page_intro('Gallery','The photo <em>archive.</em>','Browse shop photographs, supplier sheets and frame studies. Select a photograph for a closer look.','lens-light')
    archive = re.sub(r'\s*<div class="col-text section__head"\s*>.*?</div>\s*(?=<div class="archive__toolbar">)','\n    ',archive,count=1,flags=re.S)
    gallery += archive.replace('aria-labelledby="archive-h"','aria-label="Photo gallery"').replace('</section>','<p class="gallery-stock-note">Confirm current stock, brand details and lens options in store.</p></section>')
    page('gallery.html','Eyewear Photo Gallery in Jodhpur | Optical Planet','See Optical Planet shop photographs, sunglasses, optical frames and supplier colour sheets. Browse the photo gallery before your visit to Basni, Jodhpur.',gallery,'gallery.html','shop.js',dialog)
    page('credits.html', 'Eyewear Photography Credits | Optical Planet',
         'Find the photographers, original images and licences for the frame carousel, fitting room and editorial photography at Optical Planet.', credits)
    return pages
