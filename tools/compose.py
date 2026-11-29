from pathlib import Path
from datetime import date
from html import escape
from string import Template
import re
import json
from lxml import html
from PIL import Image
from showroom import render_shop
from customer_care import EYE_CARE_PHOTOS, clock_label
from shapes import shape_guide
from seo import page_head, shop_entity, write_sitemap

here = Path(__file__).resolve().parent
site = here.parent
content = here / 'templates'
raw = (content / 'index.html').read_text(encoding='utf-8')
doc = html.fromstring(raw)

def element(selector):
    return html.tostring(doc.xpath(selector)[0], encoding='unicode', with_tail=False)

def section(key):
    return re.search(r'<section\b[^>]*\bid="' + key + r'"[^>]*>.*?</section>', raw, re.S)[0]

def heading(block, label, title, copy=None):
    block = re.sub(r'(<p class="eyebrow reveal"[^>]*>).*?(</p>)', lambda m:m[1]+label+m[2],block,count=1,flags=re.S)
    block = re.sub(r'(<h2\b[^>]*>).*?(</h2>)',lambda m:m[1]+title+m[2],block,count=1,flags=re.S)
    if copy:
        block = re.sub(r'(<p class="(?:section__intro|u-lead) reveal"[^>]*>).*?(</p>)',lambda m:m[1]+copy+m[2],block,count=1,flags=re.S)
    return block

brand = '<i class="orbit-mark" aria-hidden="true"><b></b></i><span>Optical Planet</span>'
looks = []
for label, file, alt in [
    ('Ray-Ban Wayfarer','wayfarer','Polished black Ray-Ban Original Wayfarer with green lenses and open temples'),
    ('Ray-Ban Aviator','aviator','Ray-Ban Aviator sunglasses with slim metal rims, a double bridge and teardrop lenses'),
    ('Persol 714SM','persol-714','Tortoiseshell Persol 714 Steve McQueen Edition sunglasses with a folding bridge'),
]:
    src = 'images/icons/'+file+'.webp'
    with Image.open(site/src) as image:
        looks.append(dict(name=label,src=src,alt=alt,width=image.width,height=image.height))
first_look = '<img id="cover-product" src="{src}" alt="{alt}" width="{width}" height="{height}" fetchpriority="high" draggable="false">'.format(**looks[0])
intro = '''<!doctype html>
<html lang="en-IN" class="no-js">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f7f5ed">
  <!-- page metadata -->
  <link rel="stylesheet" href="css/studio.css">
  <link rel="icon" href="images/studio/orbit.png" type="image/png">
  <script>document.documentElement.className='js';</script>
</head>
<body id="top">
<a class="skip" href="#main">Skip to content</a>
<header class="masthead"><div class="masthead__inner">
  <a class="masthead__wordmark" href="#top" aria-label="Optical Planet home">BRAND</a>
  <button class="masthead__toggle" type="button" aria-expanded="false" aria-controls="nav" aria-label="Menu"><i></i><i></i></button>
  <nav class="masthead__nav" id="nav" aria-label="Main navigation">
    <a href="#catalogue">Eyewear</a><a href="#fitting-chart">Frame finder</a><a href="#lens-lab">Lens lab</a><a href="#examination">Eye care</a><a href="#archive">Gallery</a>
    <div class="social-links masthead__socials" role="group" aria-label="Social media and contact">SOCIALS</div>
  </nav>
  <a class="store-link" href="#where-to-find-us">Visit<span class="store-word"> the store</span> <span class="store-arrow" aria-hidden="true">↗</span></a>
</div></header>
<main id="main">
<section class="cover" id="cover" aria-labelledby="cover-title" data-look="0">
 <div class="cover__inside">
  <div class="cover__copy">
    <p class="kicker"><i class="target-mark" aria-hidden="true"></i> Optical shop <span>/</span> Basni, Jodhpur</p>
    <h1 id="cover-title"><span>Frame</span> <em>of mind.</em></h1>
  </div>
  <div class="display-case" role="group" aria-label="Featured frame viewer">
    <div class="display-case__ground" aria-hidden="true"></div>
    <div class="dial" aria-hidden="true"><i></i><b></b></div>
    <div class="product-position">
     <div class="product-tilt">FIRST-LOOK-IMAGE<span class="frame-reflection" aria-hidden="true"></span></div>
    </div>
    <div class="display-caption">
      <span class="look-progress" aria-hidden="true"></span>
      <div aria-live="polite" aria-atomic="true" class="look-caption"><span class="look-count" id="look-count">01 / 03</span><span class="look-name" id="look-name">FIRST-LOOK-NAME</span></div>
      <div class="look-controls"><button type="button" class="look-playback" aria-label="Pause slideshow" title="Pause slideshow" data-playing="true"><i aria-hidden="true"></i></button><button type="button" aria-label="Previous featured frame" data-step="-1">←</button><button type="button" aria-label="Next featured frame" data-step="1">→</button></div>
    </div>
  </div>
  <div class="cover__details">
    <p class="cover__intro">Try on prescription glasses and sunglasses, or visit our Basni shop for a spectacle power check.</p>
    <div class="cover__actions"><a class="cover__cta" href="catalogue.html">Explore eyewear <span aria-hidden="true">↘</span></a>
    <a class="hero-test" href="eye-test.html">Plan an eye test <span aria-hidden="true">↗</span></a></div>
  </div>
 </div>
 <script type="application/json" id="featured-frames">FEATURED-FRAMES</script>
</section>
'''.replace('BRAND',brand).replace('FIRST-LOOK-IMAGE',first_look).replace('FIRST-LOOK-NAME',looks[0]['name']).replace('FEATURED-FRAMES',json.dumps(looks))

finder = shape_guide()

lab = heading(section('lens-lab'),'Interactive lens lab','Through the <em>lens.</em>')
photos = [('pol','lake','Alpine lake reflecting a forest and the surrounding mountains'),('ar','city','A city street with taxis and illuminated buildings at dusk'),('blue','desk','A laptop on a pale wooden desk beside a plant')]
stage = '<div class="lab__stage" id="labStage" aria-label="Interactive photographic lens preview">'
for mode, photo, alt in photos:
    src = 'images/studio/lab-' + photo + '.webp'
    hidden = '' if mode=='pol' else ' hidden'
    stage += f'<div class="photo-scene" data-mode="{mode}"{hidden}><img class="untreated" src="{src}" alt="{alt}" width="1300" height="760" loading="lazy"><img class="treated" src="{src}" alt="" width="1300" height="760" loading="lazy"></div>'
stage += '''<div class="lens-edge" aria-hidden="true"></div><span class="lab__hint">Illustrative lens effect</span></div>
<div class="lens-control"><label for="lens-position">Move the lens</label><input id="lens-position" type="range" min="0" max="100" value="50"></div>'''
lab = re.sub(r'<div class="lab__stage".*?(?=<div class="lab__info")',lambda m:stage+'\n',lab,flags=re.S)
lab = re.sub(r'(<p id="labDesc">).*?(</p>)',r'\1Explore how a polarised lens can reduce reflected glare from surfaces such as water and roads.\2',lab,count=1,flags=re.S)
brands = heading(section('two-names'),'Prescription lenses &amp; coatings','ZEISS <em>&amp;</em> Crizal.')
brands = re.sub(r'<div class="brand-visual">.*?</div>', '', brands,flags=re.S)
exam = heading(section('examination'),'Eye care in store','Your eye <em>test.</em>','Bring your current glasses or prescription. Ask us about availability, timings and pricing before you visit.')
archive = heading(section('archive'),'Studio gallery','In the <em>gallery.</em>')
archive = re.sub(r'<img\b[^>]*>',lambda m: (m[0] if 'loading=' in m[0] else m[0].replace('<img ', '<img loading="lazy" ')).replace('images/editorial/sunglasses-still-life.jpg','images/studio/sun-still.webp').replace('images/editorial/eyewear-set.jpg','images/studio/optical-still.webp').replace('images/editorial/portrait-optical.jpg','images/studio/fitting-room.webp').replace('images/editorial/optical-refraction.jpg','images/studio/lens-light.webp').replace('images/editorial/hero-editorial.jpg','images/studio/fitting-portrait.webp'),archive)
total = len(doc.xpath('//*[@id="archiveGrid"]//article'))
archive = re.sub(r'\d+ photos',str(total)+' photos',archive)
faq = heading(section('marginalia'),'Questions','Before you <em>visit.</em>')
for anchor in ('kids-advice','contact-advice'):
    faq = faq.replace('<details class="disclosure">', '<details id="'+anchor+'" class="disclosure">',1)

directions = doc.xpath('//*[@class="visit-contact-actions"]/a')[0].get('href').replace('&','&amp;')
whatsapp = doc.xpath('//*[@id="request"]//a')[0].get('href')
socials = '''
  <a href="https://www.instagram.com/optical__planet/" target="_blank" rel="noopener" aria-label="Optical Planet on Instagram" title="Instagram"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.5" cy="6.7" r="1" fill="currentColor" stroke="none"/></svg></a>
  <a href="https://www.youtube.com/@opticalplanet" target="_blank" rel="noopener" aria-label="Optical Planet on YouTube" title="YouTube"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" stroke="none" fill-rule="evenodd" d="M21.6 6.9c-.3-1.2-1.1-2-2.3-2.3C17.4 4.1 12 4.1 12 4.1s-5.4 0-7.3.5C3.5 4.9 2.7 5.7 2.4 6.9 2 8.5 2 12 2 12s0 3.5.4 5.1c.3 1.2 1.1 2 2.3 2.3 1.9.5 7.3.5 7.3.5s5.4 0 7.3-.5c1.2-.3 2-1.1 2.3-2.3.4-1.6.4-5.1.4-5.1s0-3.5-.4-5.1ZM10 15.7V8.3l6 3.7Z"/></svg></a>
  <a href="https://wa.me/919784329999" target="_blank" rel="noopener" aria-label="Message Optical Planet on WhatsApp" title="WhatsApp"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 17a9 9 0 1 1 3.2 3L2.5 21.5Z"/><path d="M9 7.3c-.4-.6-1.2-.4-1.6.3-.9 1.8.8 4.3 2.5 6s4 3.1 5.5 2.5c.9-.3 1.3-1.1 1.2-1.7l-2.5-1.3-.9 1c-1.6-.7-3-2.1-3.6-3.4l.8-.9Z" fill="currentColor" stroke="none"/></svg></a>
  <a href="mailto:opticalplanet9999@gmail.com" aria-label="Email Optical Planet" title="Email"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="5" width="19" height="14" rx="2"/><path d="m3.5 6.5 8.5 6.4 8.5-6.4"/></svg></a>
'''
intro = intro.replace('SOCIALS',socials)
visit = '''<section class="section visit" id="where-to-find-us" aria-labelledby="visit-h"><div class="sheet visit-layout">
 <div id="request"><p class="eyebrow">Visit Optical Planet</p><h2 id="visit-h">See you in<br><em>Jodhpur.</em></h2>
 <div class="visit-cta"><a class="cover__cta" href="WHATSAPP" target="_blank" rel="noopener">Enquire on WhatsApp <span aria-hidden="true">↗</span></a><a class="text-link" href="DIRECTIONS" target="_blank" rel="noopener">Get directions ↗</a></div></div>
 <div class="visit-info"><div><h3>Find us</h3><address>4-gh-1 Madhuban Main Road, Shri Vifur Kripa,<br>1st Khari Ki Dhani, Sector C, Basni 1st Phase,<br>Jodhpur, Rajasthan 342005</address></div><div><h3>Opening hours</h3><p>Every day, 10:00 am – 9:00 pm</p></div><div><h3>Get in touch</h3><a href="https://wa.me/919784329999">+91 97843 29999 ↗</a><a href="mailto:opticalplanet9999@gmail.com">opticalplanet9999@gmail.com ↗</a><nav class="social-links" aria-label="Social media and contact">SOCIALS</nav></div></div>
 <details class="store-map" id="store-map" open><summary>Optical Planet location map</summary>MAP</details>
 </div></section>'''.replace('WHATSAPP',whatsapp).replace('DIRECTIONS',directions).replace('MAP',element('//*[@class="visit__map"]/iframe') + element('//*[@class="visit__map"]/figcaption/a')).replace('SOCIALS',socials)
def image_dimensions(match):
    tag = match[0]
    src = re.search(r'src="(images/studio/[^"]+)"',tag)
    if src:
        with Image.open(site/src[1]) as img:
            tag = re.sub(r'width="\d+"',f'width="{img.width}"',tag)
            tag = re.sub(r'height="\d+"',f'height="{img.height}"',tag)
    return tag

listing = json.loads(doc.xpath('string(//script[@type="application/ld+json"])'))
listing.pop('@context', None)
profiles = [link.get('href') for link in html.fragments_fromstring(socials)
            if link.get('title') in ('Instagram', 'YouTube')]
business = shop_entity(listing, doc.xpath('//*[@class="visit__map"]/figcaption/a')[0].get('href'), profiles)
address = business['address']
hours = business['openingHoursSpecification']
footer = Template((content/'footer.html').read_text(encoding='utf-8')).substitute(
    street=escape(address['streetAddress']),
    city=escape(f"{address['addressLocality']}, {address['addressRegion']} {address['postalCode']}"),
    hours=f"{clock_label(hours['opens'])} – {clock_label(hours['closes'])}",
    directions=directions, phone=escape(business['telephone']),
    phone_label=re.sub(r'^(\+91)(\d{5})(\d{5})$', r'\1 \2 \3', business['telephone']),
    email=escape(business['email']), socials=socials, year=date.today().year)
pages = render_shop(site,site,intro,finder,lab,brands,exam,archive,faq,visit,footer,element('//dialog'),image_dimensions,business,directions)

credits = html.fromstring((content/'credits.html').read_text(encoding='utf-8'))
lists = [html.tostring(x,encoding='unicode') for x in credits.xpath('//main//ul')]
credit_head = intro[:intro.index('<header')].replace('<!-- page metadata -->', page_head(
    site, 'credits.html', 'Eyewear Photography Credits | Optical Planet',
    'Find the photographers, original images and licences for the frame carousel, fitting guide and editorial photography at Optical Planet.', business))
lead = '<header class="masthead"><div class="masthead__inner"><a class="masthead__wordmark" href="index.html">'+brand+'</a><a class="text-link" href="index.html">Return to the studio ↗</a></div></header>'
editorial = [
 ('Nataliya Vaitkevich','Soft contact lens on a fingertip','https://www.pexels.com/photo/5843354/'),
 ('Fitnoz Eyewear','Rose square sunglasses','https://www.pexels.com/photo/40474278/'),
 ('Alax Matias','Fitting portrait','https://www.pexels.com/photo/17042257/'),
 ('Ksenia Chernaya','Optical fitting','https://www.pexels.com/photo/5752319/'),
 ('GlassesShop GS','Optical still life','https://www.pexels.com/photo/29348783/'),
 ('The masked Guy','Light and refraction','https://www.pexels.com/photo/4037164/'),
]
lab_sources = [('Lake','1470770841072-f978cf4d019e'),('City street','1519501025264-65ba15a82390'),('Laptop','1496181133206-80ce9b88a853')]
editorial.extend((author, alt, f'https://www.pexels.com/photo/{photo_id}/')
                 for alt, author, photo_id in EYE_CARE_PHOTOS.values())
credit_body = '<main id="main" class="credit-page section"><div class="sheet"><p class="eyebrow">Optical Planet</p><h1>Photo <em>credits.</em></h1><h2>Studio frame photographs</h2><p>'+credits.xpath('//main//p[contains(normalize-space(.), "Wikimedia Commons")]')[0].text_content().strip()+'</p>'+lists[0]
credit_body += '<h2>Frame photography</h2><p>Stock photographs illustrate frame shapes and materials. Shop photographs and catalogue sheets are supplied by Optical Planet.</p>'+lists[1]
credit_body += '''<h2>Featured sunglasses</h2><p>The carousel photographs have been cropped and their backgrounds removed. Each edited photograph uses the licence listed alongside its source.</p><ul>
<li>Ray-Ban Original Wayfarer by Jaschke. <a href="https://commons.wikimedia.org/wiki/File:Ray_Ban_Original_Wayfarer.jpg">Original photograph</a> · <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a></li>
<li>Ray-Ban Aviator by Rich Niewiroski Jr. <a href="https://commons.wikimedia.org/wiki/File:RayBanAviator.jpg">Original photograph</a> · <a href="https://creativecommons.org/licenses/by/2.5/">CC BY 2.5</a></li>
<li>Persol Steve McQueen Edition by Matti Airaksinen. <a href="https://commons.wikimedia.org/wiki/File:Persol_Steve_McQueen_Edition_sunglasses.jpg">Original photograph</a> · <a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a></li></ul>
<h2>Frame shape guide</h2><ul>
<li>Oval spectacles by Auckland Museum. Photograph cropped and background tones adjusted. <a href="https://commons.wikimedia.org/wiki/File:Spectacles_(AM_67862-3).jpg">Original photograph</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></li>
<li>Round sunglasses by Archifashiondesign. <a href="https://www.pexels.com/photo/10220086/">Pexels photograph</a></li>
<li>Frames by Fitnoz Eyewear on Pexels. <a href="https://www.pexels.com/photo/40474262/">Rectangular</a> · <a href="https://www.pexels.com/photo/40474285/">Square</a> · <a href="https://www.pexels.com/photo/40474275/">Cat-eye</a></li></ul>'''
credit_body += '<h2>Editorial photography</h2><ul>'+''.join('<li>'+title+' · '+author+' · <a href="'+url+'">Pexels</a></li>' for author,title,url in editorial)+'</ul><h2>Lens lab photography</h2><ul>'+''.join('<li>'+title+' · <a href="https://images.unsplash.com/photo-'+photo+'">Original image</a> · <a href="https://unsplash.com/license">Unsplash licence</a></li>' for title,photo in lab_sources)+'</ul></div></main>'
(site/'credits.html').write_text((credit_head+lead+credit_body+footer+'</body></html>').replace('href="index.html', 'href="./'),encoding='utf-8')
write_sitemap(site, [*pages, 'credits.html'])
