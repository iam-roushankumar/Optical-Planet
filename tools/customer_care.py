from html import escape
from datetime import time
from urllib.parse import quote


def whatsapp(message):
    return 'https://wa.me/919784329999?text=' + quote('Hello Optical Planet, ' + message, safe='')


def shop_link(label, message):
    return f'<a class="counter-link" href="{whatsapp(message)}" target="_blank" rel="noopener">{label} <span aria-hidden="true">↗</span></a>'


def clock_label(value):
    return time.fromisoformat(value).strftime('%I:%M %p').lstrip('0').replace(':00', '').lower()


def store_panel(business, directions):
    address = business['address']
    hours = business['openingHoursSpecification']
    start, end = hours['opens'], hours['closes']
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


CONTACT_LENS_PHOTO = ('images/studio/contact-lens.webp', 'A clear soft contact lens resting on a fingertip')


def contact_lens_photo(sizes, loading):
    src, alt = CONTACT_LENS_PHOTO
    return f'''<img src="{src}" srcset="images/studio/contact-lens-480.webp 480w, {src} 1200w"
      sizes="{sizes}" width="1200" height="840" loading="{loading}" decoding="async" alt="{alt}">'''


supplies = f'''
<section class="shop-section care-counter" id="care-counter" aria-labelledby="counter-heading">
  <div class="shop-wrap">
    <div class="shop-heading"><div><p class="shop-overline">In the shop</p><h2 id="counter-heading">Contacts &amp; <em>care supplies.</em></h2></div></div>
    <div class="counter-grid">
      <article class="contact-feature">
        <div class="contact-photo">{contact_lens_photo('auto, (max-width: 760px) 92vw, 26vw', 'lazy')}</div>
        <div class="contact-feature-copy"><h3><a href="contact-lenses.html">Contact lenses</a></h3><p>Trying contacts for the first time or replacing a box? <a class="contact-inline" href="contact-lenses.html">Plan your contact lens visit.</a></p>
        {shop_link('Ask about contacts', 'I’m interested in contact lenses. Could you tell me about fitting and the options you carry?')}
        <a class="product-care-tip" href="eye-care.html#contact-care">Contact lens care guide</a></div>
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
DRIVING = 'https://lookafteryoureyes.org/eye-care/driving-and-vision/'
SPECS = 'https://www.zeiss.com/vision-care/en/eye-health-and-care/health-prevention/how-should-i-take-care-of-my-prescription-spectacle-lenses.html'
EXERCISES = 'https://aapos.org/browse/glossary/entry?GlossaryKey=3f124f4e-dd18-4562-9db0-62b41097e02b'
FLASHES = 'https://www.nhs.uk/symptoms/floaters-and-flashes-in-the-eyes/'
VISION_LOSS = 'https://www.nhs.uk/conditions/vision-loss/'
CASE_CARE = 'https://www.cdc.gov/contact-lenses/about/about-cleaning-disinfecting-and-storing-contact-lenses.html'
DRY_EYE = 'https://www.nei.nih.gov/eye-health-information/eye-conditions-and-diseases/dry-eye'
CHILD_VISION = 'https://aapos.org/browse/glossary/entry?GlossaryKey=5a4b08de-551a-441e-b79f-23f5bb864d6a'
EYE_EXAM = 'https://www.nei.nih.gov/eye-health-information/healthy-vision/finding-eye-doctor/get-dilated-eye-exam'

# The same records supply image descriptions and photography credits.
EYE_CARE_PHOTOS = {
    'screen-work': ('A developer working at two monitors with a keyboard in front of him', 'Zayed Hossain', 36706460),
    'studying': ('A student reading an open book beside a desk lamp', 'Kaboompics', 5852300),
    'outdoors': ('A woodworker wearing clear protective glasses at a workbench', 'Tima Miroshnichenko', 6790940),
    'driving': ('A driver looking through the windscreen at the road ahead', 'Lachlan Ross', 7084295),
    'spectacles': ('Hands gently wiping a spectacle lens with a blue cloth', 'Kaboompics', 4736085),
    'lens-case': ('An open two-well contact lens case beside a solution bottle', 'Nataliya Vaitkevich', 5843350),
}


def care_photo(key):
    alt, _, _ = EYE_CARE_PHOTOS[key]
    path = 'images/eye-care/' + key
    return f'''<img src="{path}.webp" srcset="{path}-480.webp 480w, {path}.webp 960w"
      sizes="auto, (max-width: 900px) 92vw, (max-width: 1536px) 45vw, 690px" width="960" height="720"
      alt="{escape(alt, quote=True)}" loading="lazy" decoding="async">'''


def contact_lens_page(directions):
    first = shop_link('Ask about a first fitting', 'I’m new to contact lenses. Could you tell me how to arrange a fitting and what to bring?')
    refill = shop_link('Check a replacement box', 'I already wear contact lenses. Could you confirm whether you carry my prescribed lenses, the pack size and the price?')
    return f'''<div class="shop-wrap test-page"><nav class="crumbs" aria-label="Breadcrumb"><a href="./">Home</a><span aria-hidden="true">/</span><span>Contact lenses</span></nav>
      <div class="test-layout"><div class="test-intro"><p class="shop-overline">Basni, Jodhpur</p>
        <h1>Contact <em>lenses.</em></h1><p>Getting your first pair or down to your last box? Ask Optical Planet about fitting or check a specific lens before you visit Madhuban Main Road.</p>
        <div class="contact-portrait">{contact_lens_photo('(max-width: 760px) 92vw, (max-width: 1536px) 45vw, 690px', 'eager')}</div></div>
      <section class="visit-planner contact-options" aria-labelledby="contact-options-title">
        <h2 id="contact-options-title">First pair or refill?</h2>
        <h3>Trying contacts</h3><p>Contact lenses sit directly on the eye. Bring your glasses and ask how to get a contact lens prescription and fitting. Your spectacle power alone doesn’t tell you which lens fits.</p>{first}
        <h3>Replacing a box</h3><p>Bring your current contact lens prescription and the box. The label identifies the lens name, power, base curve and diameter. Ask the shop to confirm the exact lens and price.</p>{refill}
      </section><div class="test-bring"><h2>Daily or reusable lenses?</h2>
        <p>Daily disposables are worn once. Reusable lenses need cleaning, disinfection and replacement on the schedule set for that lens. Discuss which routine fits your day with your eye care professional.</p>
        <a class="care-source" href="https://www.cdc.gov/contact-lenses/about/about-contact-lens-types.html">CDC guide to contact lens types ↗</a><br>
        <a class="counter-link" href="eye-care.html#contact-care">How to care for contact lenses <span aria-hidden="true">↗</span></a></div></div>
      <div class="test-location"><strong>Visit Optical Planet</strong><p>Basni 1st Phase, Jodhpur · Daily, 10 am–9 pm</p><a class="counter-link" href="{directions}" target="_blank" rel="noopener">Get directions <span aria-hidden="true">↗</span></a></div></div>'''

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
            <div class="routine-photo">{care_photo(key)}</div><div class="routine-copy">
            <p class="routine-audience">{audience}</p><h3>{title}</h3>
            <ol class="habit-steps">{items}</ol>{source(publisher, url)}</div></article>''')
    return f'''<section class="shop-section" id="routines" aria-labelledby="routine-heading">
      <div class="shop-wrap"><div class="routine-choice">
        <div><p class="shop-overline">Lifestyle guide</p><h2 id="routine-heading">What fills <em>your day?</em></h2></div>
        <div><div class="routine-links" aria-label="Choose your daily routine">{''.join(tabs)}</div>
        <label class="care-check" id="remember-control" hidden><input type="checkbox" id="remember-routine"> Remember my choice on this device</label>
      </div></div><div class="routine-pages">{''.join(panels)}</div></div></section>'''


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


def eyewear_guides():
    return f'''<section class="shop-section eyewear-care" id="eyewear-care" aria-labelledby="eyewear-heading"><div class="shop-wrap">
      <div class="eyewear-heading"><h2 id="eyewear-heading">Glasses &amp; <em>contact lens care.</em></h2>
        <a class="counter-link" href="index.html#care-counter">Ask about care supplies <span aria-hidden="true">↗</span></a></div>
      <div class="eyewear-guides">
        <article id="clean-spectacles"><div class="care-guide-photo">{care_photo('spectacles')}</div>
          <h3>Clean a smudged pair of glasses</h3><ol>
          <li><strong>Lift off the grit.</strong> Rinse dusty spectacle lenses under lukewarm running water. Rubbing a dusty lens with your shirt can drag grit across the coating.</li>
          <li><strong>Wipe with a clean cloth.</strong> Use a clean microfibre lens cloth on both sides. For oily marks, use a cleaner suitable for your lens coating.</li>
          <li><strong>Check the cloth.</strong> If it keeps leaving streaks, switch to a clean one. On the go, use an individually wrapped wipe labelled for spectacle lenses.</li>
          </ol>{source('ZEISS guide to cleaning spectacles', SPECS)}
        </article>
        <article id="clean-lens-case"><div class="care-guide-photo">{care_photo('lens-case')}</div>
          <h3>Clean a reusable contact lens case</h3><p>For a standard case used with multipurpose disinfecting solution. Peroxide systems need their own case and instructions.</p><ol>
          <li><strong>Start fresh.</strong> After putting in your lenses, empty the old solution. With clean, dry hands, rub and rinse the case with fresh contact lens solution. Keep tap water away.</li>
          <li><strong>Let it air-dry.</strong> Dry the case with a clean tissue, then leave it upside down on a fresh tissue with the lids off.</li>
          <li><strong>Set a replacement reminder.</strong> Replace the case at least every three months. Write the date on the new case or set a reminder on your phone.</li>
          </ol>{source('CDC guide to cleaning and storage', CASE_CARE)} · {source('CDC contact lens habits', CDC)}
        </article>
      </div></div></section>'''


def daily_habits():
    topics = [
        ('glasses-care', 'How do I keep my spectacles clean on the go?', 'Carry a clean microfibre cloth in your glasses case. If the lenses are dusty, rinse away grit before wiping. A wrapped spectacle wipe can help with smudges. Put your glasses back in their case before dropping them into a bag with keys.', 'Step-by-step spectacle cleaning guide', '#clean-spectacles'),
        ('contact-care', 'How do I care for contact lenses?', 'Wash and dry your hands before touching your lenses. Take them out before swimming or showering. Sleep in them only if your eye care professional has prescribed overnight wear. Keep all water away from lenses and cases. Use fresh disinfecting solution for reusable lenses. Throw daily disposables away after use. If an eye becomes red or painful, remove the lens and contact an eye care professional promptly.', 'CDC contact lens care', CDC),
        ('eye-exercises', 'Can eye exercises change my spectacle power?', 'Looking into the distance and blinking can ease the discomfort of prolonged close work. These habits cannot reverse short-sightedness or replace prescription glasses. An eye specialist may prescribe specific exercises for an eye coordination problem.', 'AAPOS guide to vision therapy', EXERCISES),
        ('sun-care', 'What should I look for in sunglasses?', 'Check the label for 99–100% UVA and UVB protection. Choose a frame that covers the area around your eyes. A dark tint alone tells you little about UV protection.', 'National Eye Institute', NEI),
        ('eye-checks', 'When should I get my eyes checked?', 'If your usual glasses leave the board, road signs or reading print blurry, ask about a power check. Ask an eye doctor how often you need a full eye health exam, especially if you have diabetes or a family history of eye disease.', 'National Eye Institute', NEI),
        ('office-dryness', 'My eyes feel gritty in the office. What can I change?', 'Try turning the fan or air-conditioning vent away from your face. Take a screen break between tasks. A humidifier can help if the room air is very dry. If the gritty feeling keeps returning or makes reading difficult, tell an eye care professional when and where it happens.', 'National Eye Institute guide to dry eye', DRY_EYE),
        ('children-vision', 'What if my child holds books very close?', 'Notice whether they also squint at the board or move closer to see things across the room. Ask their teacher what they notice and share the examples with an eye doctor. Children can get used to a blurry view and may never mention it. An eye exam can check how clearly each eye sees.', 'AAPOS guide to focusing problems in children', CHILD_VISION),
        ('dilated-exam', 'What does a dilated eye exam check?', 'A power check measures the lenses you need to see clearly. During a dilated exam, an eye doctor uses drops to widen your pupils and examine the inside of your eyes for signs of disease. Ask how long your vision might be blurry afterwards and arrange a ride home if you’re having dilation.', 'National Eye Institute guide to a dilated exam', EYE_EXAM),
    ]
    answers = ''.join(f'''<details id="{key}"><summary>{title}</summary><div><p>{copy}</p>{source(publisher,url)}</div></details>''' for key,title,copy,publisher,url in topics)
    return f'''<section class="shop-section" id="everyday-questions" aria-labelledby="habits-heading">
      <div class="shop-wrap habits-layout"><div><h2 id="habits-heading">Your eye care <em>questions.</em></h2>
      <a class="counter-link" href="#urgent-care">When to get help <span aria-hidden="true">↓</span></a></div>
      <div class="habit-answers">{answers}</div></div></section>
      <aside class="shop-wrap urgent-wrap" id="urgent-care" aria-labelledby="urgent-heading"><div class="urgent-care">
        <h2 id="urgent-heading">When to seek urgent eye care</h2><div>
        <p>Sudden loss of sight, severe eye pain or a dark curtain across your vision needs emergency care now. Go to the nearest hospital emergency department. New flashes of light or a sudden increase in floating spots need an urgent eye assessment the same day.</p>
        {source('NHS on sight loss', VISION_LOSS)} {source('NHS on flashes and floaters', FLASHES)}</div>
      </div></aside>'''


def eye_care_page():
    return '''<div class="care-hero"><div class="shop-wrap care-spread"><div class="care-hero-copy">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span aria-hidden="true">/</span><span>Eye care</span></nav>
      <h1>Everyday <em>eye care.</em></h1><p>Small changes for the way you work, read and spend time outdoors. Find a routine that fits your day.</p>
      <div class="care-hero-actions"><a class="shop-button filled" href="#routines">Find my routine <span aria-hidden="true">↓</span></a>
      <a class="counter-link" href="#eyewear-care">Eyewear care <span aria-hidden="true">↓</span></a>
      <a class="counter-link" href="#urgent-care">When to get help <span aria-hidden="true">↓</span></a></div></div>
      <a href="#screen-break" class="care-landscape" aria-label="Go to the screen break timer"><img src="images/studio/lab-lake.webp" width="1300" height="760" fetchpriority="high" alt="A distant alpine ridge and its reflection in a lake">
      <i class="focus-ring" aria-hidden="true"></i><span class="landscape-caption">Take a 20-second break <b aria-hidden="true">↘</b></span></a>
      </div></div>''' + routines() + break_tool + eyewear_guides() + daily_habits() + '''
      <div class="care-foot"><div class="shop-wrap"><p>Need to check your spectacle power?</p><a class="shop-button filled" href="eye-test.html">Plan an eye test <span aria-hidden="true">↗</span></a></div></div>'''


def eye_test_page(directions):
    enquiry = whatsapp('when could I visit for a spectacle power check in Basni? Please confirm a time and the fee.')
    return f'''<div class="shop-wrap test-page"><nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span aria-hidden="true">/</span><span>Eye tests</span></nav>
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
      <div class="test-location"><strong>Optical Planet</strong><p>4-gh-1 Madhuban Main Road, Basni 1st Phase, Jodhpur</p><a class="counter-link" href="{directions}" target="_blank" rel="noopener">Get directions <span aria-hidden="true">↗</span></a></div></div>'''
