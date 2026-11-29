from lxml import html


def power_preview(exam):
    """Reuse the shop's original eye chart in both the showroom and eye-care guide."""
    doc = html.fromstring(exam)
    rows = doc.get_element_by_id('examChart').xpath('./p')
    letters = ''.join(html.tostring(row,encoding='unicode',with_tail=False) for row in rows)
    return f'''<div class="vision-demo">
      <div class="vision-controls">
        <label for="examRange">Example prescription</label>
        <div class="vision-power"><output id="examOut" for="examRange">−2.50 D</output>
          <div class="vision-steps"><button type="button" data-power-step="-1" aria-label="Decrease power by 0.25 dioptres">−</button><button type="button" data-power-step="1" aria-label="Increase power by 0.25 dioptres">+</button></div>
        </div>
        <input id="examRange" type="range" min="-6" max="3" step="0.25" value="-2.5" aria-valuetext="Minus 2.50 dioptres">
        <div class="vision-scale" aria-hidden="true"><span>−6.00</span><span>0.00</span><span>+3.00</span></div>
        <label class="correction-control"><input type="checkbox" id="vision-correction"><span aria-hidden="true"></span>Put on corrected lenses</label>
        <p class="vision-explanation" id="vision-explanation">At this minus power, distant details are softer than the print held close.</p>
        <p class="vision-note">Illustrative only. Actual vision varies with viewing distance and your eyes’ ability to focus.</p>
      </div>
      <div class="vision-view">
        <div class="vision-views" role="group" aria-label="Choose distance target">
          <button type="button" data-vision-view="street" aria-pressed="true">Street scene</button><button type="button" data-vision-view="chart" aria-pressed="false">Eye chart</button>
        </div>
        <div class="vision-stage" data-view="street">
          <div class="vision-distance"><img class="vision-street" src="images/studio/lab-city.webp" alt="Distant buildings, taxis and street lights" width="1300" height="760" loading="lazy">
            <div class="vision-chart" aria-label="Distance letter chart" hidden>{letters}</div>
          </div>
          <span class="distance-label">Distance</span>
          <div class="vision-near"><span class="near-label">Near · 40 cm</span>
            <div class="reading-card"><b>Optical Planet</b><p>Madhuban Main Road</p><small>Basni, Jodhpur</small></div>
          </div>
        </div>
      </div>
    </div>'''


def with_power_preview(exam, widget):
    doc = html.fromstring(exam)
    old = doc.xpath('.//div[@class="exam__instrument"]')[0]
    grid = old.getparent()
    grid.remove(old)
    grid.set('class','exam-steps-block')
    title = html.Element('h3',{'class':'guide-sim-title'})
    title.text = 'Try the vision simulator'
    grid.addnext(title)
    title.addnext(html.fromstring(widget))
    return html.tostring(doc,encoding='unicode')
