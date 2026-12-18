STAR = ''
def status(dark=False):
    c = "#fff" if dark else "#000"
    return f'<div class="ph-st" style="color:{c}"><b>9:41</b><span><i></i><i></i><i></i></span></div>'

A = '''<div class="ph" aria-hidden="true"><div class="ph-body"><div class="ph-scr">
''' + status() + '''
<div class="ph-in">
<p class="ph-k">Ihre Wohnung</p>
<p class="ph-t">3 Zimmer · 78 m² · Arkonaplatz</p>
<p class="ph-k" style="margin-top:14px">Marktwert</p>
<p class="ph-big">612.000 €</p>
<span class="ph-chip">+4,1 % in 12 Monaten</span>
<svg class="ph-chart" viewBox="0 0 200 92" preserveAspectRatio="none"><defs><linearGradient id="phg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF7A2F" stop-opacity=".28"/><stop offset="1" stop-color="#FF7A2F" stop-opacity="0"/></linearGradient></defs>
<path class="ph-area" d="M0,70 C20,66 30,72 50,60 S80,52 100,50 S130,40 150,34 S180,20 200,14 L200,92 L0,92Z" fill="url(#phg)"/>
<path class="ph-line" d="M0,70 C20,66 30,72 50,60 S80,52 100,50 S130,40 150,34 S180,20 200,14" fill="none" stroke="#FF7A2F" stroke-width="2.4" stroke-linecap="round" pathLength="1"/>
<circle class="ph-dot" cx="200" cy="14" r="4" fill="#FF7A2F"/></svg>
<div class="ph-ax"><span>2022</span><span>2023</span><span>2024</span><span>2025</span><span>2026</span></div>
<div class="ph-card"><p class="ph-k">Wertspanne</p><div class="ph-range"><i style="left:47%"></i></div><div class="ph-ax"><span>585.000 €</span><span>640.000 €</span></div></div>
<p class="ph-note">Beispielwohnung · Werte zur Veranschaulichung</p>
</div></div></div></div>'''

B = '''<div class="ph" aria-hidden="true"><div class="ph-body"><div class="ph-scr">
''' + status() + '''
<div class="ph-in">
<p class="ph-k">Bewertung · Granseer Straße</p>
<p class="ph-big">7.850 €<small>/m²</small></p>
<p class="ph-t">6 % über dem Schnitt im Kiez</p>
<div class="ph-bars">
<div><span>Ihre Wohnung</span><b>7.850</b><i style="--w:100%;background:#FF7A2F"></i></div>
<div><span>Arkonaplatz</span><b>7.410</b><i style="--w:94%"></i></div>
<div><span>Berlin-Mitte</span><b>6.980</b><i style="--w:89%"></i></div>
<div><span>Berlin gesamt</span><b>5.140</b><i style="--w:65%"></i></div>
</div>
<div class="ph-grid"><div><b>14</b><span>Vergleichs-<br>verkäufe</span></div><div><b>Altbau</b><span>Baujahr<br>1895</span></div><div><b>612 T€</b><span>Marktwert<br>gesamt</span></div></div>
<p class="ph-note">Beispielwohnung · Werte zur Veranschaulichung</p>
</div></div></div></div>'''

C = '''<div class="ph ph-dark" aria-hidden="true"><div class="ph-body"><div class="ph-scr">
<div class="ph-wall"></div>
''' + status(True) + '''
<div class="ph-lock"><p>Mittwoch, 17. Dezember</p><strong>9:41</strong></div>
<div class="ph-noti"><div class="ph-noti-h"><span class="ph-app">B</span><b>Buchert Immobilien</b><em>jetzt</em></div><p><b>Ihre Bewertung ist fertig</b><br>Marktwert Ihrer Wohnung am Arkonaplatz: 612.000 €</p></div>
<div class="ph-widget"><div><p class="ph-k">Marktwert</p><p class="ph-mid">612.000 €</p><span class="ph-chip">+4,1 %</span></div>
<svg viewBox="0 0 100 44" preserveAspectRatio="none"><path class="ph-line" d="M0,36 C12,34 18,38 28,30 S45,26 55,24 S72,18 82,14 S94,8 100,6" fill="none" stroke="#FF7A2F" stroke-width="2.2" stroke-linecap="round" pathLength="1"/></svg></div>
<p class="ph-note ph-note-d">Beispiel zur Veranschaulichung</p>
</div></div></div>'''
