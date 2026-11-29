from pathlib import Path
from urllib.parse import quote
from html import escape
from PIL import Image
import numpy as np

# Image numbers refer to the store-supplied sheets in images/optimised.
# Optical dimensions are lens width, bridge width and temple length, in mm.
optical = [
    ('9519',21,'Soft square','Ink black',(51,16,142),.457),
    ('9522',22,'Soft square','Pale green',(51,14,140),.368),
    ('9526',23,'Soft square','Warm brown',(51,18,142),.425),
    ('9532',24,'Soft square','Chestnut',(50,16,140),.402),
    ('9523',25,'Soft square','Warm brown',(50,15,140),.445),
    ('9500',26,'Soft square','Amber brown',(50,16,140),.464),
    ('9502',27,'Soft square','Cherry red',(51,16,142),.454),
    ('9524',28,'Cat-eye','Ink black',(50,15,140),.342),
    ('9503',29,'Soft square','Charcoal',(51,16,142),.431),
]
models = [
    dict(key='tr90-'+code,title='TR90 '+code,kind='Optical',shape=shape,colour=colour,
         size=size,photos=[photo],crop=(.02,0,.98,ratio),photo=photo,code=code)
    for code,photo,shape,colour,size,ratio in optical
]
models += [
    dict(key='montblanc-0254',title='Montblanc 0254',kind='Sun',shape='Square',colour='Blue / amber',photos=[11,10],photo=11,code='0254',crop=(0,.025,1,.715)),
    dict(key='tom-ford-0278',title='Tom Ford 0278',kind='Sun',shape='Double bridge',colour='Black',photos=[9],photo=9,code='0278',crop=(.015,.06,.98,.815)),
    dict(key='marc-jacobs-300',title='Marc Jacobs 300',kind='Sun',shape='Oversized square',colour='Black gradient',photos=[12],photo=12,code='300',crop=(.005,.02,.98,.83)),
]
by_key = {m['key']:m for m in models}
display_order = ['tr90-9519','montblanc-0254','tr90-9502','tom-ford-0278','tr90-9522','tr90-9524','marc-jacobs-300','tr90-9526','tr90-9503','tr90-9500','tr90-9532','tr90-9523']

# The matching three-quarter photograph on each supplier sheet.
angle_crops = {
    '9519': (12,307,294,442), '9522': (29,270,316,394), '9526': (14,294,298,419),
    '9532': (29,296,604,546), '9523': (13,302,299,434), '9500': (7,318,576,562),
    '9502': (9,302,580,581), '9524': (29,250,316,379), '9503': (7,290,580,554),
}

def neutral_paper(crop):
    rgb = np.asarray(crop.convert('RGB'),dtype=float)
    paper = np.median(rgb,axis=(0,1))
    return Image.fromarray((rgb * 256 / paper).clip(0,255).astype('uint8'))

def make_photos(original, stage):
    target = stage/'images/catalogue'
    target.mkdir(exist_ok=True,parents=True)
    for m in models:
        src = original/f'images/optimised/photo-{m["photo"]}.webp'
        dest = target/(m['key']+'.webp')
        with Image.open(src) as im:
            left,top,right,bottom = m['crop']
            lower = im.width*bottom if m['kind']=='Optical' else im.height*bottom
            crop = im.crop((round(im.width*left),round(im.height*top),round(im.width*right),round(lower)))
            if m['kind']=='Optical':
                # Remove the uniform lavender cast of the printed sheet's ground.
                crop = neutral_paper(crop)
                angle = neutral_paper(im.crop(angle_crops[m['code']]))
                m['angle_file'] = m['key']+'-temple.webp'
                m['angle_width'],m['angle_height'] = angle.size
                angle.save(target/m['angle_file'],quality=92,method=5)
            crop.thumbnail((1080,920),Image.Resampling.LANCZOS)
            crop.save(dest,quality=89,method=5)
            m['width'],m['height'] = crop.size

def model_url(m):
    return 'frames/'+m['key']+'.html'

def photo(m, eager=False):
    return f'<img src="images/catalogue/{m["key"]}.webp" width="{m["width"]}" height="{m["height"]}" alt="{escape(m["colour"]+" "+m["shape"].lower()+" frame, "+m["title"])}" loading="{"eager" if eager else "lazy"}">'

def enquiry(m):
    text = f'Hello Optical Planet, is the {m["title"]} available to try in your Jodhpur store? I would like to check the colours and fit.'
    return 'https://wa.me/919784329999?text='+quote(text,safe='')

def save_button(m, compact=False):
    label = escape('Save '+m['title']+' to shortlist',quote=True)
    style = 'save-icon' if compact else 'shop-button'
    caption = '' if compact else '<span>Save frame</span>'
    return f'<button type="button" class="save-frame {style}" data-save="{m["key"]}" data-title="{escape(m["title"],quote=True)}" aria-pressed="false" aria-label="{label}" title="{label}" hidden><i class="bookmark" aria-hidden="true"></i>{caption}</button>'

def card(m, shelf=False):
    classes = 'frame-row' if shelf else 'frame-card'
    shape = escape(m['shape'])
    size = ','.join(map(str,m.get('size',())))
    angle = ''
    if 'angle_file' in m and not shelf:
        angle = f'<span class="angle-preview" aria-hidden="true"><img src="images/catalogue/{m["angle_file"]}" alt="" width="{m["angle_width"]}" height="{m["angle_height"]}" loading="lazy"></span>'
    return f'''<article class="{classes}" data-kind="{m['kind']}" data-shape="{shape}" data-size="{size}">
<a href="{model_url(m)}"><div class="frame-image {'optical-image' if m['kind']=='Optical' else 'sun-image'}">{photo(m)}{angle}</div>
<div class="frame-caption"><p>{m['kind']} <span> / </span> {shape}</p><h3>{escape(m['title'])}</h3>
<span class="frame-meta">{escape('Blue / amber and black' if m['key']=='montblanc-0254' else m['colour'])}</span></div><span class="frame-arrow" aria-hidden="true">↗</span></a>{'' if shelf else save_button(m,True)}</article>'''
