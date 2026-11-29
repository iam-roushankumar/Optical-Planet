from html import escape
from urllib.parse import quote


# Each photograph shows the named frame straight on, including both lenses.
shapes = {
    'rectangular': ('Rectangular', 'Wide lenses with a shallow profile. The straight brow and lower edges make the corners easy to see.', 'Burgundy optical glasses with wide rectangular lenses'),
    'oval': ('Oval', 'Each lens is wider than it is tall, with a continuous curve all the way around.', 'Fine silver spectacles with two narrow oval lenses'),
    'round': ('Round', 'The lenses are almost as tall as they are wide, giving each rim a circular outline.', 'Round silver-rimmed sunglasses with a fine chain'),
    'square': ('Square', 'A level brow, deep lenses and four distinct corners give these frames their boxier outline.', 'Dark tortoiseshell sunglasses with deep square lenses and softly rounded corners'),
    'cat-eye': ('Cat-eye', 'Follow the top edge outwards. The rims sweep up towards the temples and taper towards the bridge.', 'Tortoiseshell sunglasses with raised, pointed outer corners'),
}
face_suggestions = {
    'round': ('rectangular', 'For a round face, try a straight brow line for contrast.'),
    'oval': ('square', 'For an oval face, try a deeper square lens for a bolder outline.'),
    'square': ('round', 'For a square face, try a round rim to contrast with the angles of the jaw.'),
    'heart': ('oval', 'For a heart-shaped face, try a fine oval rim for a lighter brow line.'),
}


def shape_guide():
    tabs = []
    panels = []
    for index,(key,(name,description,alt)) in enumerate(shapes.items()):
        photo = f'images/shapes/{key}.webp'
        tabs.append(f'''<button type="button" role="tab" id="frame-{key}" aria-controls="panel-{key}" aria-selected="{'true' if index==0 else 'false'}" tabindex="{0 if index==0 else -1}">
            <img src="{photo}" width="1100" height="440" alt="" loading="lazy">{name}</button>''')
        message = quote(f'Hello Optical Planet, which {name.lower()} frames can I try in your Jodhpur store?',safe='')
        panels.append(f'''<div class="shape-panel{' is-active' if index==0 else ''}" id="panel-{key}" role="tabpanel" aria-labelledby="frame-{key}">
            <figure><img src="{photo}" width="1100" height="440" alt="{escape(alt)}" loading="lazy"></figure>
            <div class="shape-description"><h3>{name} frames</h3><p>{description}</p>
            <a class="shop-button" href="https://wa.me/919784329999?text={message}" target="_blank" rel="noopener">Ask about this shape <span aria-hidden="true">↗</span></a></div></div>''')
    options = ''.join(f'<option value="{key}" data-frame="{frame}" data-advice="{escape(advice,quote=True)}">{key.capitalize()} face</option>' for key,(frame,advice) in face_suggestions.items())
    return f'''<section class="section" id="fitting-chart" aria-labelledby="fitting-h"><div class="sheet shape-guide">
      <div class="shape-heading"><h2 id="fitting-h">Find your <em>shape.</em></h2>
      <label class="shape-face">Suggest a frame for my face<select id="face-choice"><option value="">Choose a face shape</option>{options}</select></label></div>
      <div class="shape-tabs" role="tablist" aria-label="Frame shape">{''.join(tabs)}</div>
      {''.join(panels)}
      <p class="shape-advice" role="status"></p>
      <a class="text-link js-size-link" href="catalogue.html#size-finder">Find my frame size</a>
    </div></section>'''
