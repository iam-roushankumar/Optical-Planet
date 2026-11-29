from html import escape
import re
from frames import by_key, card, display_order, enquiry, make_photos, model_url, models, photo, save_button
from catalogue_tools import catalogue_tools
from customer_care import care_entry, eye_care_page, eye_test_page, supplies
from vision import power_preview, with_power_preview

def render_shop(stage, original, intro, finder, lab, brands, exam, archive, faq, visit, end, dimensions):
    make_photos(original,stage)
    model_folder = stage/'frames'
    model_folder.mkdir(exist_ok=True)
    header,hero = intro.split('<main id="main">',1)
    header = header.replace('<link rel="stylesheet" href="css/studio.css">','<link rel="stylesheet" href="css/studio.css">\n  <link rel="stylesheet" href="css/shop.css">')
    primary_nav = '''<a href="catalogue.html">Catalogue</a><a href="guide.html">Fitting guide</a><a href="#vision-simulator">Vision simulator</a><a href="eye-care.html">Eye care</a><a href="gallery.html">Gallery</a>'''
    header = re.sub(r'(<nav class="masthead__nav"[^>]*>).*?(?=<div class="social-links)',lambda m:m[1]+'\n    '+primary_nav+'\n    ',header,flags=re.S)
    footer = end[end.index('<footer>'):end.index('</footer>')+9]
    dialog = end[end.index('<dialog'):end.index('</dialog>')+9]
    def page(path,title,description,body,active=None,script=None,extra=''):
        head = re.sub(r'<title>.*?</title>','<title>'+escape(title)+'</title>',header)
        head = re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="'+escape(description,quote=True)+'">',head)
        if path!='index.html':
            head = head.replace('href="#top" aria-label="Optical Planet home"','href="index.html" aria-label="Optical Planet home"').replace('href="#where-to-find-us"','href="index.html#where-to-find-us"').replace('href="#vision-simulator"','href="index.html#vision-simulator"')
        if active:
            head = head.replace('href="'+active+'">','href="'+active+'" aria-current="page">',1)
        foot = footer if path=='index.html' else footer.replace('class="footer-logo" href="#top"','class="footer-logo" href="index.html"')
        foot = foot.replace('<a href="credits.html">', '<a href="eye-test.html">Plan an eye test</a><a href="credits.html">')
        if path in ('index.html', 'eye-care.html', 'eye-test.html'):
            head = head.replace('</head>', '<link rel="stylesheet" href="css/care.css">\n</head>')
        scripts = '<script src="js/modern-app.js" defer></script>'
        if script:
            scripts += '<script src="js/'+script+'" defer></script>'
        if path=='index.html':
            scripts += '<script src="js/shop.js" defer></script>'
        output = head+'<main id="main">'+body+'</main>'+foot+extra+scripts+'</body></html>'
        if path.startswith('frames/'):
            output = re.sub(r'(href|src)="(?!#|https?:|mailto:|tel:)([^"]+)"',r'\1="../\2"',output)
        (stage/path).write_text(re.sub(r'<img\b[^>]*>',dimensions,output),encoding='utf-8')

    feature=by_key['montblanc-0254']
    homepage_catalogue=f'''<section class="shop-section" id="catalogue" aria-labelledby="home-frames"><div class="shop-wrap">
    <div class="shop-heading"><div><p class="shop-overline">From the collection</p><h2 id="home-frames">The frame <em>catalogue.</em></h2></div>
    <a class="shop-button" href="catalogue.html">Browse all {len(models)} models <span aria-hidden="true">↗</span></a></div>
    <nav class="collection-links" aria-label="Shop departments"><a href="catalogue.html#type=Optical">Prescription glasses</a><a href="catalogue.html#type=Sun">Sunglasses</a><a href="#care-counter">Contacts &amp; care supplies</a></nav>
    <div class="shelf-layout"><a class="home-feature" href="{model_url(feature)}"><div class="feature-photo">{photo(feature)}</div>
    <div class="feature-caption"><div><p>Sun frames</p><h3>{feature['title']}</h3></div><span aria-hidden="true">↗</span></div></a>
    <div class="shelf-list">{''.join(card(by_key[k],True) for k in ['tr90-9519','tr90-9502','tom-ford-0278'])}</div></div></div></section>'''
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
    hero = hero.replace('href="#catalogue"','href="catalogue.html"').replace('Explore eyewear <span aria-hidden="true">↘</span></a>', 'Explore eyewear <span aria-hidden="true">↘</span></a> <a class="hero-test" href="eye-test.html">Plan an eye test <span aria-hidden="true">↗</span></a>')
    page('index.html','Optical Planet — Eyewear & Eye Care in Jodhpur','Explore prescription glasses, sunglasses, contact lenses, spectacle care and eye testing at Optical Planet in Basni, Jodhpur.',hero+utility+homepage_catalogue+supplies+simulator+care_entry+desk+visit,script='studio.js')
    page('eye-care.html','Everyday eye care & screen breaks — Optical Planet','Practical routines for desk work, studying, driving and outdoor work, plus contact lens care and a guided screen break.',eye_care_page(),'eye-care.html','care.js')
    page('eye-test.html','Plan an eye test in Basni, Jodhpur — Optical Planet','Plan an in-store spectacle power check, see what to bring and ask Optical Planet in Basni to confirm your preferred visit time.',eye_test_page(),script='care.js')

    crumbs = '<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Studio</a><span aria-hidden="true">/</span>'
    def page_intro(name,title,description):
        return '<div class="page-intro"><div class="shop-wrap">'+crumbs+'<span>'+name+'</span></nav><h1>'+title+'</h1><p>'+description+'</p></div></div>'
    options = ''.join('<option>'+escape(shape)+'</option>' for shape in sorted({m['shape'] for m in models}))
    filters = '''<div class="catalogue-filters"><div class="kind-tabs" role="group" aria-label="Frame category">'''+''.join(
        f'<button type="button" data-filter-kind="{kind}" aria-pressed="{"true" if kind=="All" else "false"}">{label}</button>'
        for kind,label in [('All','All frames'),('Optical','Optical'),('Sun','Sunglasses')])+'''</div>
        <label class="shape-filter">Shape <select id="frame-shape"><option value="">All shapes</option>'''+options+'''</select></label>
        <p id="frame-count" role="status">12 models</p></div>'''
    catalogue = page_intro('Catalogue','Frame <em>catalogue.</em>','Explore optical frames and sunglasses for your next visit to our Jodhpur store. <a class="catalogue-care-link" href="index.html#care-counter">Looking for contacts or cleaning supplies? ↗</a>')
    active_size = '<div id="size-result" tabindex="-1" hidden><span></span><button type="button">Clear size</button></div>'
    catalogue += '<section class="shop-wrap catalogue-body" aria-label="Frame models">'+catalogue_tools()+active_size+filters+'<div class="catalogue-grid">'+''.join(card(by_key[k]) for k in display_order)+'</div><div id="empty-models" hidden><p>No frames match this combination.</p><button type="button" class="shop-button">Show all frames</button></div></section>'
    page('catalogue.html','Frame catalogue — Optical Planet, Jodhpur','Browse optical frames and sunglasses by style, colour and frame shape. See model specifications and enquire about trying a pair in store.',catalogue,'catalogue.html','catalogue.js')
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
        views = ''
        if 'angle_file' in m:
            views = f'''<div class="model-angles" role="group" aria-label="Frame angle">
            <button type="button" aria-pressed="true" data-photo-file="{m['key']}.webp">Front</button>
            <button type="button" aria-pressed="false" data-photo-file="{m['angle_file']}" data-photo-alt="{escape(m['title']+' viewed at a three-quarter angle',quote=True)}" data-width="{m['angle_width']}" data-height="{m['angle_height']}">Angled</button></div>'''
        section = f'''<div class="shop-wrap model-page">{crumbs}<a href="catalogue.html">Catalogue</a><span aria-hidden="true">/</span><span>{m['title']}</span></nav>
        <div class="model-spread"><div class="model-viewer"><figure class="model-visual {'optical-image' if optical else 'sun-image'}">{photo(m,True)}
        <span class="loupe-layer" hidden aria-hidden="true"><span class="loupe-photo"></span></span></figure>
        <div class="model-photo-tools" hidden>{views}<button type="button" class="loupe-toggle" aria-pressed="false" aria-describedby="loupe-help"><i aria-hidden="true"></i>Magnify</button></div>
        <p id="loupe-help" role="status"></p></div><section class="model-copy">
        <p class="shop-overline">{'Optical frames' if optical else 'Sunglasses'}</p><h1>{m['title']}</h1><p class="model-shape">{m['shape']} · {colours}</p>
        <dl class="facts"><div><dt>Model reference</dt><dd>{m['code']}</dd></div><div><dt>{'Material' if optical else 'Collection'}</dt><dd>{materials}</dd></div></dl>{sizes}
        <a class="shop-button filled" href="{enquiry(m)}" target="_blank" rel="noopener">Ask about this frame <span aria-hidden="true">↗</span></a>
        <div class="model-shortlist" data-model-keys="{' '.join(display_order)}" hidden>{save_button(m)}<a href="catalogue.html#shortlist">My shortlist (<span data-saved-count>0</span>)</a></div>
        <p class="model-note">Message the shop to confirm availability, colours and fitting options.</p>
        {sources}</section></div>
        <div class="model-bottom"><a class="text-link" href="catalogue.html">← Back to catalogue</a><a class="text-link" href="index.html#where-to-find-us">Visit the store ↗</a></div></div>'''
        page(model_url(m),m['title']+' — Optical Planet frame catalogue',m['title']+' frame details, catalogue photography and fitting enquiries in Jodhpur.',section,'catalogue.html','catalogue.js')

    exam = exam.replace('href="#request"', 'href="eye-test.html"')
    exam = with_power_preview(exam,widget)
    topics=[('fitting-chart','Frame fitting',finder),('lens-lab','Lens comparison',lab),('two-names','ZEISS &amp; Crizal',brands),('examination','Eye tests',exam),('marginalia','Common questions',faq)]
    guide=page_intro('Fitting guide','The fitting <em>guide.</em>','Choose a topic to explore frame fit, prescription lenses or your next eye test.')
    guide += '<div class="shop-wrap guide-layout"><nav class="guide-menu" aria-label="Guide topics">'+''.join(f'<a href="#{key}">{label}<span aria-hidden="true">↗</span></a>' for key,label,_ in topics)+'</nav>'
    guide += '<div class="guide-panels">'+''.join(block.replace('href="#request"','href="index.html#request"') for _,_,block in topics)+'</div></div>'
    page('guide.html','Fitting guide & eye care — Optical Planet','Explore our frame finder, photographic lens comparison, fitting advice and eye testing information.',guide,'guide.html','shop.js')
    def gallery_category(match):
        article = match[0]
        if any(name in article for name in ('editorial/portrait-optical.jpg','editorial/optical-refraction.jpg')):
            article = article.replace('data-category="Sunglasses"','data-category="Eyeglasses"').replace('>Sunglasses<','>Eyeglasses<')
        return article
    archive = re.sub(r'<article\b.*?</article>',gallery_category,archive,flags=re.S)
    gallery=page_intro('Gallery','The photo <em>archive.</em>','Browse shop photographs, original supplier sheets and editorial frame studies.')
    gallery += re.sub(r'<div class="col-text section__head">.*?</div>','',archive,count=1,flags=re.S).replace('aria-labelledby="archive-h"','aria-label="Photo gallery"')
    page('gallery.html','Eyewear photo gallery — Optical Planet','Explore Optical Planet photographs and supplier catalogues.',gallery,'gallery.html','shop.js',dialog)
