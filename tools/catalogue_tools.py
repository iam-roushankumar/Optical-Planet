from html import escape
from frames import by_key, display_order, model_url, photo


size_finder = '''<section id="size-finder" class="fit-panel" aria-labelledby="size-title" hidden>
  <div class="fit-figure" data-measure="lens" aria-hidden="true">
    <div class="fit-legend"><span id="diagram-view">Front view</span><span>TR90 9519</span></div>
    <div class="fit-drawing">
      <img class="front-view" src="images/catalogue/tr90-9519.webp" width="559" height="267" alt="">
      <img class="temple-view" src="images/catalogue/tr90-9519-temple.webp" width="282" height="135" alt="" hidden>
      <i class="measure-line"></i>
    </div>
    <p id="diagram-caption">Lens width · across one lens</p>
  </div>
  <form class="size-form">
    <h2 id="size-title">Find my <em>frame size.</em></h2>
    <p>Look inside the arm of a pair that fits you. Enter its three numbers in order, like <strong>51 □ 16 – 142</strong>.</p>
    <div class="size-fields">
      <label>Lens width<input name="lens" id="size-lens" type="text" inputmode="numeric" pattern="[1-9][0-9]?" required placeholder="51"></label>
      <label>Bridge<input name="bridge" type="text" inputmode="numeric" pattern="[1-9][0-9]?" required placeholder="16"></label>
      <label>Temple<input name="temple" type="text" inputmode="numeric" pattern="[1-9][0-9]{0,2}" required placeholder="142"></label>
    </div>
    <button class="shop-button filled" type="submit">Find matching frames <span aria-hidden="true">↓</span></button>
    <small>Compare SIZE_COUNT frames with published measurements. Similar sizes are within 2 mm at the lens and bridge and 5 mm at the temple.</small>
  </form>
</section>'''


def catalogue_tools():
    ordered = [by_key[k] for k in display_order]
    def row(title, content, header=False):
        tag = 'th' if header else 'td'
        scope = ' scope="col"' if header else ''
        cells = ''.join(f'<{tag}{scope} data-compare="{m["key"]}" hidden>{content(m)}</{tag}>' for m in ordered)
        return f'<tr><th scope="{"col" if header else "row"}">{title}</th>{cells}</tr>'
    def heading(m):
        return f'<a href="{model_url(m)}">{photo(m)}<span>{escape(m["title"])}</span></a>'
    def remove(m):
        return f'<button type="button" data-remove="{m["key"]}" aria-label="Remove {escape(m["title"])} from shortlist">Remove</button>'
    rows = [row('Shape',lambda m:escape(m['shape'])),
            row('Colour',lambda m:'Blue / amber and black' if m['key']=='montblanc-0254' else escape(m['colour']))]
    for index,label in enumerate(['Lens width','Bridge','Temple']):
        rows.append(row(label,lambda m:str(m['size'][index])+' mm' if m.get('size') else 'Ask in store'))
    rows.append(row('Shortlist',remove))
    mode_bar = f'''<div class="catalogue-tools" data-model-keys="{' '.join(display_order)}" aria-label="Catalogue tools" role="group" hidden>
        <button type="button" class="tool-toggle" aria-expanded="false" aria-controls="size-finder">Find my size <span class="tool-plus" aria-hidden="true">+</span></button>
        <button type="button" class="tool-toggle" aria-expanded="false" aria-controls="shortlist"><i class="bookmark" aria-hidden="true"></i> My shortlist <span data-saved-count>0</span></button></div>'''
    compare = f'''<section id="shortlist" class="shortlist-panel" aria-labelledby="shortlist-title" hidden>
      <div class="shortlist-head"><h2 id="shortlist-title">Your <em>shortlist.</em></h2>
      <a id="shortlist-enquiry" class="shop-button filled" href="https://wa.me/919784329999" target="_blank" rel="noopener" hidden>Ask to try these in store <span aria-hidden="true">↗</span></a></div>
      <p id="shortlist-empty">Save a frame using the bookmark on its photo. Your picks will appear here to compare.</p>
      <div class="comparison-scroll" role="region" aria-label="Compare saved frames" tabindex="0" hidden>
      <table class="comparison-table" aria-label="Saved frame specifications"><thead>{row('Frame',heading,True)}</thead><tbody>{''.join(rows)}</tbody></table></div></section>'''
    measured = sum('size' in model for model in ordered)
    return mode_bar + size_finder.replace('SIZE_COUNT',str(measured)) + compare
