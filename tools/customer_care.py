from html import escape
from datetime import time
from urllib.parse import quote


def whatsapp(message):
    return 'https://wa.me/919784329999?text=' + quote('Hello Optical Planet, ' + message, safe='')


def shop_link(label, message):
    return f'<a class="counter-link" href="{whatsapp(message)}" target="_blank" rel="noopener">{label} <span aria-hidden="true">↗</span></a>'


def store_panel(business, directions):
    address = business['address']
    hours = business['openingHoursSpecification']
    start, end = hours['opens'], hours['closes']
    def clock_label(value):
        return time.fromisoformat(value).strftime('%I:%M %p').lstrip('0').replace(':00', '').lower()
    return f'''<template id="visit-template"><dialog class="visit-panel" aria-labelledby="quick-visit-heading">
      <header class="visit-panel-head"><div><p class="shop-overline">Basni, Jodhpur</p>
      <h2 id="quick-visit-heading">Visit <em>Optical Planet.</em></h2></div>
      <button type="button" class="visit-close" aria-label="Close store details" autofocus>×</button></header>
      <div class="visit-panel-body">
        <p class="shop-clock" data-opens="{start}" data-closes="{end}" hidden></p>
        <p class="panel-hours">Daily, <time datetime="{start}">{clock_label(start)}</time>–<time datetime="{end}">{clock_label(end)}</time> · Jodhpur time</p>
        <address>{escape(address['streetAddress'])}, {escape(address['addressLocality'])}, {escape(address['addressRegion'])} {escape(address['postalCode'])}</address>
        <div class="visit-panel-actions"><a class="shop-button filled" href="{directions}" target="_blank" rel="noopener">Get directions <span aria-hidden="true">↗</span></a>
        <a class="shop-button" href="tel:{escape(business['telephone'])}">Call the shop</a></div>
        <div class="visit-panel-links"><a href="https://wa.me/919784329999" target="_blank" rel="noopener">Message on WhatsApp <span aria-hidden="true">↗</span></a>
        <a href="eye-test.html">Plan an eye test <span aria-hidden="true">→</span></a>
        <a href="index.html#store-map">See the shop on the map <span aria-hidden="true">→</span></a></div>
      </div></dialog></template>'''


supplies = f'''
<section class="shop-section care-counter" id="care-counter" aria-labelledby="counter-heading">
  <div class="shop-wrap">
    <div class="shop-heading"><div><p class="shop-overline">In the shop</p><h2 id="counter-heading">Contacts &amp; <em>care supplies.</em></h2></div></div>
    <div class="counter-grid">
      <article class="contact-feature">
        <div><h3><a href="contact-lenses.html">Contact lenses</a></h3><p>Trying contacts for the first time or replacing a box? <a class="contact-inline" href="contact-lenses.html">Plan your contact lens visit.</a></p>
        {shop_link('Ask about contacts', 'I’m interested in contact lenses. Could you tell me about fitting and the options you carry?')}
        <a class="product-care-tip" href="eye-care.html#contact-care">Contact lens care guide</a></div>
        <img src="images/frames/contact-lens-case.webp" width="571" height="551" loading="lazy" alt="Pink contact lens case with left and right lids">
      </article>
      <div class="supply-list">
        <article><h3>Spectacle cleaning kits</h3><p>Ask which cleaner and cloth suit the coating on your glasses.</p>
        {shop_link('Ask about a kit', 'which spectacle cleaning kits are available, and how do I choose one for my lens coating?')}</article>
        <article><h3>Spectacle wipes</h3><p>For smudges on the go. Check which wipes suit your lenses before you use them.</p>
        {shop_link('Ask about wipes', 'do you have spectacle lens wipes? Please let me know the pack sizes and prices.')}</article>
      </div>
    </div>
  </div>
</section>'''


care_entry = '''
<section class="shop-section care-entry" id="daily-care" aria-labelledby="home-care-title">
  <div class="shop-wrap"><div class="care-spread">
    <div class="care-entry-copy"><p class="shop-overline">Everyday eye care</p>
      <h2 id="home-care-title">Long day at <em>a screen?</em></h2>
      <p>Make your desk easier on your eyes, take a guided screen break, or find a routine for studying, driving or working outdoors.</p>
      <a class="shop-button filled" href="eye-care.html">Explore eye care <span aria-hidden="true">↗</span></a>
    </div>
    <figure class="care-landscape"><img src="images/studio/lab-lake.webp" width="1300" height="760" loading="lazy" alt="Mountain peaks reflected in a quiet alpine lake"><i class="focus-ring" aria-hidden="true"></i></figure>
  </div></div>
</section>'''


AOA = 'https://www.aoa.org/healthy-eyes/eye-and-vision-conditions/computer-vision-syndrome'
NEI = 'https://www.nei.nih.gov/eye-health-information/healthy-vision/how-eyes-work/keep-your-eyes-healthy'
CDC = 'https://www.cdc.gov/contact-lenses/prevention/index.html'
DRIVING = 'https://www.college-optometrists.org/news/2023/october/wear-glasses-night-driving'
SPECS = 'https://www.zeiss.com/vision-care/en/eye-health-and-care/health-prevention/how-should-i-take-care-of-my-prescription-spectacle-lenses.html'
EXERCISES = 'https://aapos.org/browse/glossary/entry?GlossaryKey=3f124f4e-dd18-4562-9db0-62b41097e02b'
FLASHES = 'https://www.nhs.uk/symptoms/floaters-and-flashes-in-the-eyes/'
VISION_LOSS = 'https://www.nhs.uk/conditions/vision-loss/'


def contact_lens_page():
    first = shop_link('Ask about a first fitting', 'I’m new to contact lenses. Could you tell me how to arrange a fitting and what to bring?')
    refill = shop_link('Check a replacement box', 'I already wear contact lenses. Could you confirm whether you carry my prescribed lenses, the pack size and the price?')
    return f'''<div class="shop-wrap test-page"><nav class="crumbs" aria-label="Breadcrumb"><a href="./">Studio</a><span aria-hidden="true">/</span><span>Contact lenses</span></nav>
      <div class="test-layout"><div class="test-intro"><p class="shop-overline">Basni, Jodhpur</p>
        <h1>Contact <em>lenses.</em></h1><p>Getting your first pair or down to your last box? Ask Optical Planet about fitting or check a specific lens before you visit Madhuban Main Road.</p></div>
      <section class="visit-planner contact-options" aria-labelledby="contact-options-title">
        <img src="images/frames/contact-lens-case.webp" width="571" height="551" alt="Pink contact lens case with left and right lids">
        <h2 id="contact-options-title">First pair or refill?</h2>
        <h3>Trying contacts</h3><p>Contact lenses sit directly on the eye. Bring your glasses and ask how to get a contact lens prescription and fitting. Your spectacle power alone doesn’t tell you which lens fits.</p>{first}
        <h3>Replacing a box</h3><p>Bring your current contact lens prescription and the box. The label identifies the lens name, power, base curve and diameter. Ask the shop to confirm the exact lens and price.</p>{refill}
      </section><div class="test-bring"><h2>Daily or reusable lenses?</h2>
        <p>Daily disposables are worn once. Reusable lenses need cleaning, disinfection and replacement on the schedule set for that lens. Discuss which routine fits your day with your eye care professional.</p>
        <a class="care-source" href="https://www.cdc.gov/contact-lenses/about/about-contact-lens-types.html">CDC guide to contact lens types ↗</a><br>
        <a class="counter-link" href="eye-care.html#contact-care">How to care for contact lenses <span aria-hidden="true">↗</span></a></div></div>
      <div class="test-location"><strong>Visit Optical Planet</strong><p>Basni 1st Phase, Jodhpur · Daily, 10 am–9 pm</p><a class="counter-link" href="./#where-to-find-us">Map &amp; directions <span aria-hidden="true">↗</span></a></div></div>'''

ROUTINES = [
    ('screen-work', 'Screen work', 'For developers & desk workers', 'Set up your screen.', [
        ('Before you open the editor', 'Place the screen about an arm’s length away, with its centre a little below eye level. Increase your editor’s font size until you can sit back comfortably.'),
        ('Between tasks', 'Every 20 minutes, look at something about 6 metres away for 20 seconds. A build or test run is a handy cue. Blink fully a few times when you return.'),
        ('When you see reflections', 'Turn the screen side-on to the window and adjust the blinds. If blur or discomfort keeps returning, tell an eye care professional how far away your screens sit.'),
    ], AOA, 'American Optometric Association'),
    ('studying', 'Studying', 'For students & close-up reading', 'Give small print some space.', [
        ('Set up your page', 'Light the page evenly and enlarge digital text until you can read without leaning in.'),
        ('Between chapters', 'Put your phone down during a reading break. Look across the room or out of a window and let your eyes shift focus.'),
        ('If the board looks blurry', 'Note whether the trouble is with the board, a book or both. Tell a parent or an eye care professional and arrange an eye check.'),
    ], AOA, 'American Optometric Association'),
    ('outdoors', 'Outdoor work', 'For field work & dusty workshops', 'Protect your eyes on site.', [
        ('In daylight', 'Choose sunglasses labelled 99–100% UVA and UVB protection. A brimmed hat gives more shade around your eyes.'),
        ('Around dust or flying chips', 'Use safety eyewear rated for the task. Ask the site supervisor which goggles or side protection the job requires, including options that fit over your glasses.'),
        ('Before wiping your glasses', 'Rinse loose grit from spectacle lenses with lukewarm water before using a clean microfibre cloth. Keep the cloth inside its case between jobs.'),
    ], NEI, 'National Eye Institute'),
    ('driving', 'Driving', 'For drivers & regular commuters', 'See the road more clearly.', [
        ('Before you leave', 'Clean your glasses and both sides of the windscreen. Wear the distance correction prescribed for driving.'),
        ('As daylight fades', 'Put dark sunglasses away before dusk. Keep your clear prescription pair within reach before you set off.'),
        ('If headlights become a problem', 'Pull over safely if glare or blur makes it hard to see. Arrange an eye examination if this is new or keeps happening.'),
    ], DRIVING, 'College of Optometrists'),
]


def source(label, url):
    return f'<a class="care-source" href="{escape(url, quote=True)}">{label} <span aria-hidden="true">↗</span></a>'


def routines():
    tabs = []
    panels = []
    for key, label, audience, title, steps, url, publisher in ROUTINES:
        tabs.append(f'<a href="#{key}" id="choose-{key}">{label}</a>')
        items = ''.join(f'<li><strong>{step}</strong><p>{copy}</p></li>' for step, copy in steps)
        panels.append(f'''<article class="routine-panel" id="{key}">
            <p class="routine-audience">{audience}</p><h3>{title}</h3>
            <ol class="habit-steps">{items}</ol>{source(publisher, url)}</article>''')
    return f'''<section class="shop-section" id="routines" aria-labelledby="routine-heading">
      <div class="shop-wrap routine-layout"><div class="routine-choice">
        <p class="shop-overline">Lifestyle guide</p><h2 id="routine-heading">What fills <em>your day?</em></h2>
        <div class="routine-links" aria-label="Choose your daily routine">{''.join(tabs)}</div>
        <label class="care-check" id="remember-control" hidden><input type="checkbox" id="remember-routine"> Remember my choice on this device</label>
      </div><div class="routine-pages">{''.join(panels)}</div></div></section>'''


break_tool = '''
<section class="break-band" id="screen-break" aria-labelledby="break-heading"><div class="shop-wrap break-layout">
  <div class="break-copy"><p class="shop-overline">The 20–20–20 rule</p><h2 id="break-heading">Time to <em>look away.</em></h2>
    <p>Every 20 minutes of close work, pick something about 20 feet (6 metres) away. Rest your gaze there for 20 seconds and blink naturally.</p>
  </div>
  <div class="break-device" data-phase="ready" hidden>
    <span class="timer-status" role="status">Ready for a distance break</span>
    <div class="clock-face"><span class="timer-value" role="timer" aria-label="Time remaining">00:20</span><span class="timer-ticks" aria-hidden="true"></span></div>
    <div class="timer-actions"><button type="button" class="shop-button" data-timer="break">Start 20-second break</button>
      <button type="button" class="timer-secondary" data-timer="work">Remind me in 20 min</button><button type="button" class="timer-secondary" data-timer="cancel" hidden>Cancel timer</button></div>
    <label class="care-check" id="sound-control" hidden><input type="checkbox" id="break-sound"> Play a soft chime</label>
    <p class="timer-hint">Keep this tab open for the timer.</p>
  </div>
</div></section>'''


def daily_habits():
    topics = [
        ('glasses-care', 'How do I clean my spectacles?', 'Rinse away loose dust with lukewarm water. Use a clean microfibre cloth and a cleaner approved for your coating. On the go, use a wipe labelled for spectacle lenses. Keep keys and glasses in separate pockets.', 'ZEISS spectacle care', SPECS),
        ('contact-care', 'How do I care for contact lenses?', 'Wash and dry your hands before touching your lenses. Take them out before swimming or showering. Sleep in them only if your eye care professional has prescribed overnight wear. Keep all water away from lenses and cases. Use fresh disinfecting solution for reusable lenses. Throw daily disposables away after use. If an eye becomes red or painful, remove the lens and contact an eye care professional promptly.', 'CDC contact lens care', CDC),
        ('eye-exercises', 'Can eye exercises change my spectacle power?', 'Looking into the distance and blinking can ease the discomfort of prolonged close work. These habits cannot reverse short-sightedness or replace prescription glasses. An eye specialist may prescribe specific exercises for an eye coordination problem.', 'AAPOS guide to vision therapy', EXERCISES),
        ('sun-care', 'What should I look for in sunglasses?', 'Check the label for 99–100% UVA and UVB protection. Choose a frame that covers the area around your eyes. A dark tint alone tells you little about UV protection.', 'National Eye Institute', NEI),
        ('eye-checks', 'When should I get my eyes checked?', 'If your usual glasses leave the board, road signs or reading print blurry, ask about a power check. Ask an eye doctor how often you need a full eye health exam, especially if you have diabetes or a family history of eye disease.', 'National Eye Institute', NEI),
    ]
    answers = ''.join(f'''<details id="{key}"><summary>{title}</summary><div><p>{copy}</p>{source(publisher,url)}</div></details>''' for key,title,copy,publisher,url in topics)
    return f'''<section class="shop-section" id="everyday-questions" aria-labelledby="habits-heading">
      <div class="shop-wrap habits-layout"><div><p class="shop-overline">Everyday questions</p><h2 id="habits-heading">Care for eyes <em>&amp; eyewear.</em></h2>
      <a class="counter-link" href="index.html#care-counter">Find care supplies <span aria-hidden="true">↗</span></a></div>
      <div class="habit-answers">{answers}</div></div></section>
      <aside class="shop-wrap urgent-wrap" aria-labelledby="urgent-heading"><div class="urgent-care">
        <h2 id="urgent-heading">When to seek urgent eye care</h2><div>
        <p>Sudden loss of sight, severe eye pain or a dark curtain across your vision needs emergency care now. Go to the nearest hospital emergency department. New flashes of light or a sudden increase in floating spots need an urgent eye assessment the same day.</p>
        {source('NHS on sight loss', VISION_LOSS)} {source('NHS on flashes and floaters', FLASHES)}</div>
      </div></aside>'''


def eye_care_page():
    return '''<div class="care-hero"><div class="shop-wrap care-spread"><div class="care-hero-copy">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Studio</a><span aria-hidden="true">/</span><span>Eye care</span></nav>
      <h1>Everyday <em>eye care.</em></h1><p>Small changes for the way you work, read and spend time outdoors. Find a routine that fits your day.</p>
      <div class="care-hero-actions"><a class="shop-button filled" href="#routines">Find my routine <span aria-hidden="true">↓</span></a>
      <a class="counter-link" href="#everyday-questions">Glasses &amp; contact care <span aria-hidden="true">↓</span></a></div></div>
      <a href="#screen-break" class="care-landscape" aria-label="Go to the screen break timer"><img src="images/studio/lab-lake.webp" width="1300" height="760" fetchpriority="high" alt="A distant alpine ridge and its reflection in a lake">
      <i class="focus-ring" aria-hidden="true"></i><span class="landscape-caption">Take a 20-second break <b aria-hidden="true">↘</b></span></a>
      </div></div>''' + routines() + break_tool + daily_habits() + '''
      <div class="care-foot"><div class="shop-wrap"><p>Need to check your spectacle power?</p><a class="shop-button filled" href="eye-test.html">Plan an eye test <span aria-hidden="true">↗</span></a></div></div>'''


def eye_test_page():
    enquiry = whatsapp('when could I visit for a spectacle power check in Basni? Please confirm a time and the fee.')
    return f'''<div class="shop-wrap test-page"><nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Studio</a><span aria-hidden="true">/</span><span>Eye tests</span></nav>
      <div class="test-layout"><div class="test-intro"><p class="shop-overline">In-store eye testing</p><h1>Check your <em>spectacle power.</em></h1>
        <p>Road signs getting fuzzy? Holding your phone further away? Ask the Basni shop for a time to check your glasses prescription.</p></div>
      <section class="visit-planner" aria-labelledby="planner-heading"><p class="shop-overline">Basni, Jodhpur</p><h2 id="planner-heading">Plan your visit.</h2><p>Open daily, 10 am–9 pm. Choose what works for you and ask the shop to confirm the time and fee.</p>
        <form action="https://wa.me/919784329999" method="get" target="_blank" rel="noopener" id="test-enquiry" hidden>
          <label>Preferred day<select id="visit-day"><option value="">Next available day</option></select></label>
          <label>Time of day<select id="visit-time"><option value="">Any time during opening hours</option><option data-until="13">Morning (10 am–1 pm)</option><option data-until="17">Afternoon (1–5 pm)</option><option data-until="21">Evening (5–9 pm)</option></select></label>
          <input type="hidden" name="text"><button class="shop-button filled" type="submit">Review WhatsApp message <span aria-hidden="true">↗</span></button>
          <p class="planner-note">You send the message in WhatsApp. Your visit is confirmed when the shop replies.</p>
        </form>
        <a id="test-fallback" class="shop-button filled" href="{enquiry}" target="_blank" rel="noopener">Ask about an eye test ↗</a>
        <div class="phone-alternative">Prefer to call? <a href="tel:+919784329999">+91 97843 29999</a></div>
      </section><div class="test-bring"><h2>Bring along</h2><ul><li>Your current glasses and any previous prescription.</li><li>The distance you usually sit from your screen, if desk work feels uncomfortable.</li></ul>
        <a class="counter-link" href="guide.html#examination">See how the test works <span aria-hidden="true">↗</span></a></div></div>
      <div class="test-location"><strong>Optical Planet</strong><p>4-gh-1 Madhuban Main Road, Basni 1st Phase, Jodhpur</p><a class="counter-link" href="index.html#where-to-find-us">Map &amp; directions <span aria-hidden="true">↗</span></a></div></div>'''
