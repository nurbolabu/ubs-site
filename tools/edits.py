"""Client edits on top of the original design (from "Comments to the site.docx").

Summary (details in CHANGES.md):
  * Services: IT Consulting & Audit, Comprehensive IT Solutions and Certified Service Center
    are removed; the service line-up is now IT outsourcing & support, warranty service and
    post-warranty service & repair (texts supplied by the client, formatted as requested).
  * About: team list removed, founder photo added (placeholder until the photo arrives).
  * Contacts: CEO and sales department block, landline placeholder.
  * Partners: "Our Partners Include", HP / Lenovo statuses corrected, Xerox wording neutral.
  * Logo ribbon: Belkin removed, current partner portfolio shown.
  * Mentions of certified service / audit of telecom systems / "over 32 specialists" removed.
"""
import html as htmllib
import json

import seo
import re

import components as C
import services as S

SHARED_ZERO = {'4711345103'}


def norm_text(s):
    s = htmllib.unescape(s).replace('\xa0', ' ')
    return re.sub(r'\s+', ' ', s).strip()


# English text replacements applied before translation (key = normalised original text).
REPLACE = {
    # Home hero, slide 2: no consulting / certified service any more
    'Comprehensive IT consulting, maintenance, and certified technical support. We optimize your infrastructure to ensure seamless business continuity and maximum efficiency.':
        'IT outsourcing, technical support, warranty and post-warranty service of office equipment. We keep your infrastructure running so your business works without interruptions.',
    # Services page cards
    '<a href="/ubs-services" style="color: inherit">IT Consulting & Audit</a>':
        '<a href="/it-consulting-audit">IT Outsourcing & Support</a>',
    '<a href="/ubs-services" style="color: inherit">Full IT maintenance covering servers, network devices, computers, and telecommunication systems. We evaluate your infrastructure and recommend improvements to ensure maximum security and efficiency</a>':
        '<a href="/it-consulting-audit">Help desk user support, workstation maintenance and a dedicated IT specialist on your site. Your infrastructure stays under professional control</a>',
    'Comprehensive IT Solutions': 'Warranty Service',
    'We supply and install original hardware, build robust network systems, license software, and integrate customized IT solutions using trusted global brands.':
        'Warranty support for equipment: technical consultations, help with malfunctions and handling of warranty claims after purchase.',
    'Service Support': 'Post-Warranty Service',
    'Professional maintenance of printers, workstations, laptops, servers, and data storage systems':
        'Diagnostics, repair and preventive maintenance of office equipment to extend its service life',
    'We provide reliable after-sales and certified technical support backed by manufacturers to ensure your devices operate efficiently.':
        'We provide reliable after-sales support, warranty and post-warranty service to keep your equipment operating efficiently.',
    'We equip industrial corporations with reliable IT solutions, from workstations to telecommunication systems, backed by certified on-site service to minimize operational downtime.':
        'We equip industrial corporations with reliable IT solutions, from workstations to office equipment, backed by on-site service to minimize operational downtime.',
    # Information security page: no "32+" claim
    'Protecting your enterprise data is a top priority for our 32+ specialized professionals. Operating from Almaty, Astana, and Atyrau, our experts integrate robust security protocols into your systems, ensuring your business data remains secure, compliant, and continuously monitored against vulnerabilities.':
        'Protecting your enterprise data is a top priority for our specialists. Operating from Almaty, Astana, and Atyrau, our experts integrate robust security protocols into your systems, ensuring your business data remains secure, compliant, and continuously monitored against vulnerabilities.',
    # About: one long block split into paragraphs (client: "clear paragraphs")
    'Since its establishment in 1996, UBS Establishment has aimed to be more than just a technology supplier—it strives to be a strategic and reliable partner in the digital transformation journey of its clients. The company has grown steadily thanks to its commitment to quality and professionalism, along with strong partnerships with the world’s leading IT manufacturers. On this page, you’ll discover our company history, vision, values, and the dedicated teams behind our success—along with detailed information about our branches and long-standing experience serving key sectors across Kazakhstan.':
        'Since its establishment in 1996, UBS Establishment has aimed to be more than just a technology supplier—it strives to be a strategic and reliable partner in the digital transformation journey of its clients. At that time, UBS operated under MDS Arabia. In 2009, it became an independent company.<br><br>The company has grown steadily thanks to its commitment to quality and professionalism, along with strong partnerships with the world’s leading IT manufacturers.<br><br>On this page, you’ll discover our company history, vision, values, and the dedicated teams behind our success—along with detailed information about our branches and long-standing experience serving key sectors across Kazakhstan.',
    # Partners page
    'Our Certified Partners Include:': 'Our Partners Include:',
    'Official HP Amplify Member': 'HP Amplify Synergy Partner',
    'Authorized distributor of hardware and infrastructure solutions': 'Lenovo 360 Authorized Partner',
    'Certified distributor of printing and office solutions': 'Printing and office solutions',
    '<ul><li>Provide genuine, original products directly from the source</li><li>Offer certified technical support backed by manufacturers</li><li>Grant access to exclusive partner programs and promotions</li><li>Ensure continuous software licensing and updates</li><li>Deliver and implement solutions with high efficiency and reliability</li></ul>':
        '<ul><li>Provide genuine, original products directly from the source</li><li>Offer technical support backed by manufacturers</li><li>Grant access to exclusive partner programs and promotions</li><li>Ensure continuous software licensing and updates</li><li>Deliver and implement solutions with high efficiency and reliability</li></ul>',
}
_PARTNERS_INTRO = ('we have become an authorized distributor and trusted solutions provider',
                   'we have become an authorized partner and trusted solutions provider')


def replace_text(text):
    k = norm_text(text)
    if k in REPLACE:
        return REPLACE[k]
    if _PARTNERS_INTRO[0] in k:
        return k.replace(*_PARTNERS_INTRO).replace('backed by certified support', 'backed by manufacturer support')
    return text


# Nov 2026 comments: the "Request a Consultation" section is removed from these pages
_REQUEST_FORM = {
    'index': '2620252603', 'ubs-services': '3350073003', 'it-outsourcing': '2765811503',
    'warranty-service': '2767207103', 'service-support': '2767265203', 'delivery': '2767381003',
    'information-security': '2767440403', 'contacts-ubs': '3403001403',
}
EDITS = {
    # Tilda founder block replaced by team.founder() (large photo + text), shown before the team list
    'about-ubs': {'skip': {'2626429403'}},
    # Certified Service Center card removed from the services page
    'ubs-services': {'skip': {'3350072703'}},
    # Sales department and service center after the contact card
    'contacts-ubs': {'after_block': {'554': C.team}},
}
for _slug, _rid in _REQUEST_FORM.items():
    EDITS.setdefault(_slug, {}).setdefault('skip', set()).add(_rid)

# Bracket labels removed (Nov 2026); the title and text under them move up into their place
LIFT_LABELS = {
    'index': ['[ ABOUT US ]'],
    'about-ubs': ['[ COMPANY ]'],
    'delivery': ['[ PROCESS ]'],
    'information-security': ['[ PROCESS ]'],
}
_DROP = 'zzdropzz'
_RES = ['', '960', '640', '480', '320']


def _attr(el, name, res):
    """Tilda value of a field at a resolution, falling back to the larger resolutions."""
    for r in _RES[:_RES.index(res) + 1][::-1]:
        v = el.get('data-field-%s%s-value' % (name, '-res-%s' % r if r else ''))
        if v not in (None, ''):
            try:
                return float(v)
            except ValueError:
                return None
    return None


_MEDIA = {'': None, '960': 'max-width:1199px', '640': 'max-width:959px',
          '480': 'max-width:639px', '320': 'max-width:479px'}


def before_zero(page, rec):
    """Edits on the Tilda source of a positioned block, before it is converted."""
    mark_headings(page, rec)
    for label in LIFT_LABELS.get(page.slug, []):
        lift_label(rec, label)


def mark_headings(page, rec):
    """Texts listed in seo.HEADINGS become h1/h2/h3 (zero.py reads data-h)."""
    keys = seo.HEADINGS.get(page.slug)
    if not keys:
        return
    for el in rec.select('.t396__elem'):
        if el.get('data-elem-type') != 'text':
            continue
        atom = el.select_one('.tn-atom')
        if atom is not None and atom.get('href'):
            continue
        t = norm_text(el.get_text(' ')).lower()
        for key, tag in keys.items():
            if t == key or (t.startswith(key) and len(t) < 90 and not t[len(key)].isalnum()):
                el['data-h'] = tag
                break


def lift_label(rec, label):
    """Plan the move: new tops (per element number and resolution) are stored on the record and
    written as CSS overrides after conversion (positions come from Tilda's CSS, element N = eN)."""
    elems = rec.select('.t396__elem')
    lab = None
    for el in elems:
        if el.get('data-elem-type') == 'text' and norm_text(el.get_text(' ')) == label:
            lab = el
    if lab is None:
        return
    art = rec.select_one('.t396__artboard')
    num = {id(el): i + 1 for i, el in enumerate(elems)}
    tops = {id(el): {r: _attr(el, 'top', r) for r in _RES} for el in elems}
    lefts = {id(el): {r: _attr(el, 'left', r) for r in _RES} for el in elems}
    plan = {'tops': {}, 'heights': {}}
    for r in _RES:
        lt, ll = tops[id(lab)][r], lefts[id(lab)][r]
        if lt is None or ll is None:
            continue
        below = [el for el in elems if el is not lab and tops[id(el)][r] is not None and tops[id(el)][r] > lt]
        col = [el for el in below if lefts[id(el)][r] is not None and abs(lefts[id(el)][r] - ll) <= 5]
        if not col:
            continue
        d = min(tops[id(el)][r] for el in col) - lt
        stacked = r in ('640', '480', '320')
        for el in below:
            if stacked or (el.get('data-elem-type') == 'text' and lefts[id(el)][r] is not None and lefts[id(el)][r] >= ll - 5):
                plan['tops'].setdefault(num[id(el)], {})[r] = tops[id(el)][r] - d
        if stacked and art is not None:
            for rr in _RES[:_RES.index(r) + 1][::-1]:
                v = art.get('data-artboard-height' + ('-res-%s' % rr if rr else ''))
                if v:
                    plan['heights'][r] = float(v) - d
                    break
    rec['data-lift'] = json.dumps(plan)
    # the label itself is dropped after conversion (keeps the element numbering of the block)
    atom = lab.select_one('.tn-atom') or lab
    atom.string = _DROP


def lift_css(rec, scope):
    if not rec.get('data-lift'):
        return ''
    plan = json.loads(rec['data-lift'])
    out = []
    for r in _RES:  # every resolution written explicitly, in cascade order
        rules = []
        for n, by_res in plan['tops'].items():
            # effective new top at this resolution: own value or the nearest larger one
            for rr in _RES[:_RES.index(r) + 1][::-1]:
                if rr in by_res:
                    rules.append('%s .e%s{top:%dpx}' % (scope, n, round(by_res[rr])))
                    break
        if r in plan['heights']:
            rules.append('%s{height:%dpx}' % (scope, round(plan['heights'][r])))
        if rules:
            out.append('@media (%s){%s}' % (_MEDIA[r], ''.join(rules)) if _MEDIA[r] else ''.join(rules))
    return '\n'.join(out)


FULL_NAME = 'Universal Business Systems Establishment (UBS Establishment)'
HOME_AVATARS = [  # left to right: the three round photos in "Who we are"
    ('36623839-lifestyle-people-emo.jpg', 'home-samer.jpg', 'Samer Abu-Laban'),
    ('33646533-expressive-redhead-b.jpg', 'home-rula.jpg', 'Rula Haddad'),
    ('35316530-young-bearded-man-wi.jpg', 'home-andrey.jpg', 'Andrey Ilchenko'),
]


def _drop_marked(html):
    return re.sub(r'<div class="el el--text e\d+"[^>]*><div class="a">%s</div></div>\n?' % _DROP, '', html)


def get(slug):
    return EDITS.get(slug, {})


# ---------------------------------------------------------------- helpers on generated CSS
def shift_block(css, scope, dy, grow=None):
    """Move every element of a positioned section down by dy px and grow its height."""
    grow = dy if grow is None else grow

    def fix_rule(m):
        sel, body = m.group(1), m.group(2)
        s = sel.strip()
        if re.fullmatch(r'%s \.e\d+' % re.escape(scope), s):
            body = re.sub(r'(?<![-\w])top:([^;}]+)', lambda t: 'top:calc(%s + %dpx)' % (t.group(1), dy), body)
        elif scope in [x.strip() for x in s.split(',')]:
            body = re.sub(r'(?<![-\w])height:(\d+)px', lambda h: 'height:%dpx' % (int(h.group(1)) + grow), body)
        return '%s{%s}' % (sel, body)
    out = []
    for chunk in re.split(r'(@media[^{]*\{)', css):
        out.append(chunk if chunk.startswith('@media') else re.sub(r'([^{}@]+)\{([^{}]*)\}', fix_rule, chunk))
    return ''.join(out)


def button_only_link(html):
    """Service cards: only the «Learn more» button is a link (not the card, title or text)."""
    m = re.search(r'<div class="el el--button[^"]*"[^>]*><a class="a" href="([^"]+)"', html)
    if not m:
        return html
    href = re.escape(m.group(1))
    html = re.sub(r'(<div class="el el--shape[^"]*"[^>]*>)<a class="a" href="[^"#]*"></a>', r'\1<div class="a"></div>', html)
    return re.sub(r'<a href="%s"[^>]*>(.*?)</a>' % href, r'\1', html, flags=re.S)


def on_zero(page, n, rec, html, css):
    """Called for every positioned (non-header) section; n = its order on the page."""
    slug = page.slug
    scope = '#' + re.search(r'<section id="([^"]+)"', html).group(1)
    text = rec.get_text(' ')
    html = _drop_marked(html)
    lc = lift_css(rec, scope)
    if lc:
        css += '\n' + lc
    if slug == 'index' and 'Licensed Software' in text and '<h1' not in html:
        # the slider titles change, so the page heading is the company name, for readers only
        html = re.sub(r'(<section[^>]*>)', lambda m: m.group(1) + '\n<h1 class="visually-hidden">%s</h1>'
                      % htmllib.escape(seo.HOME_H1[page.lang]), html, count=1)
    if slug == 'index' and '+20' in text:
        html = team_arrow(page, html, css, scope)
        html = html.replace('UBS Establishment', FULL_NAME, 1)
        for old, new, who in HOME_AVATARS:
            html = re.sub(r'src="([^"]*/)?assets/img/%s"(?: alt="[^"]*")?' % re.escape(old),
                          lambda m: 'src="%sassets/img/team/%s" alt="%s"' % (m.group(1) or '', new, page.t(who)), html)
    if slug == 'about-ubs' and 'ABOUT UBS' in text.upper() and 'Since its establishment' in text:
        html = html.replace('UBS Establishment', FULL_NAME, 1)
    if slug == 'ubs-services':
        html = button_only_link(html)
    if slug == 'ubs-services' and 'REACH YOUR LOCAL MANAGER' in text:
        html = re.sub(r'<div class="el el--text e\d+"[^>]*><div class="a">\[0\d\]</div></div>\n?', '', html)
    if slug == 'about-ubs' and 'Safa Butrous' in text:
        html, css = founder_photo(page, html, css, scope)
    if n == 0 and (slug in S.SERVICES or slug in ('delivery', 'information-security')):
        html, css = S.service_hero(page, html, css, scope)
    elif slug in S.SERVICES:
        if 'How We Work' in text:
            return S.service_detail(page, rec), ''
    return html, css


ARROW = ('<svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
         '<path d="M4 12h15M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" '
         'stroke-linecap="round" stroke-linejoin="round"/></svg>')


def team_arrow(page, html, css, scope):
    """Home, 'Who we are': the blue '+20' circle next to the team photos becomes an arrow
    that leads to the team list on the About page. The arrow lives inside the circle itself,
    so both always stay on one line with the photos."""
    html = re.sub(r'<div class="el el--text (e\d+)"([^>]*)><div class="a">\+20</div></div>\n?', '', html)
    # the small light-blue circle (the only round shape filled with #72d5ff)
    circle = re.search(r'%s \.(e\d+) \.a\{border-radius:44px[^}]*#72d5ff' % re.escape(scope), css).group(1)
    m = re.search(r'<div class="el el--shape (%s)"([^>]*)><div class="a"></div></div>' % circle, html)
    link = ('<div class="el el--shape %s team-more"%s><a class="a" href="@@/about-ubs/#team" '
            'aria-label="%s"><span class="team-more__in">%s</span></a></div>') % (
        m.group(1), m.group(2), page.t('Our team'), ARROW)
    return html[:m.start()] + link + html[m.end():]


FOUNDER_PHOTO = '@/assets/img/founder.svg'  # replace with the real photo (e.g. founder.jpg)


def founder_photo(page, html, css, scope):
    css = shift_block(css, scope, 250)
    photo = ('<div class="el founder-photo" data-anim="fadein" data-anim-duration="2" data-anim-mobile="y">'
             '<img src="%s" alt="%s" width="200" height="200" loading="lazy"></div>') % (
        FOUNDER_PHOTO, page.t('Safa Butrous, founder of UBS Establishment'))
    html = html.replace('<div class="z__bg"></div><div class="z__filter"></div>',
                        '<div class="z__bg"></div><div class="z__filter"></div>\n' + photo, 1)
    html = html.replace(' z--visible', '', 1)
    css += '\n%s .founder-photo{top:30px;left:calc(50%% - 100px);width:200px;height:200px;z-index:4}' % scope
    css += ('\n%s .founder-photo img{display:block;width:200px;height:200px;border-radius:50%%;'
            'object-fit:cover;box-shadow:0 20px 50px rgba(0,119,255,.12)}') % scope
    return html, css


def _hero_fix(scope):
    # Tilda kept 1585/1405/1275 px tall placeholders on tablets: give the cover image a sane height
    out = []
    for mq, h in (('max-width:1199px', 480), ('min-width:640px) and (max-width:959px', 420)):
        out.append('@media (%s){%s{height:%dpx}%s .e1{top:0;height:%dpx}}' % (mq, scope, h, scope, h))
    return '\n'.join(out)


EXTRA_CSS = {
    # About intro: air under the long text before the figures (tablet/phone) and the block edge (960 grid)
    'about-ubs': _hero_fix('#s415403') + '\n@media (max-width:1199px){#s429203 .e8{padding-bottom:24px}}',
    'our-partners': _hero_fix('#s878003'),
    'our-clients': _hero_fix('#s071503'),
}


def extra_css(slug):
    return S.EXTRA_CSS.get(slug, '') + EXTRA_CSS.get(slug, '')


_HERO_SMALL = ('@media (max-width:959px){#s400963 .e10 .a,#s400963 .e13 .a,#s400963 .e14 .a{font-size:30px}}'
               '@media (max-width:639px){#s400963 .e10 .a,#s400963 .e13 .a,#s400963 .e14 .a{font-size:23px}}')
LANG_CSS = {
    # long single words in the home hero titles: smaller on phones
    'ru': _HERO_SMALL + '@media (min-width:1200px){#s429203 .e6 .a{font-size:60px}}',  # «О КОМПАНИИ / UBS» in two lines
    # "Біз қалай жұмыс істейміз" (Delivery, Security): one line on tablets, photo lower on phones
    'kk': _HERO_SMALL + '@media (min-width:640px) and (max-width:959px){#s380603 .e13 .a,#s440003 .e13 .a{font-size:40px}}'
                        '@media (max-width:479px){#s380603 .e1,#s440003 .e1{top:124px}}',
}


def _labels_above_titles():
    """Why-us circles: long RU/KK words reach the [01]..[04] marks; on screens below 1200 px
    the marks sit above their titles instead of beside them."""
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        'docs/assets/css/page-ubs-services.css')
    css = open(path, encoding='utf8').read()
    out = []
    for media, block in S._media_blocks(css):
        if not media:
            continue
        for title, label in (('e7', 'e9'), ('e10', 'e12'), ('e13', 'e15'), ('e16', 'e18')):
            m = re.search(r'#s072903 \.%s\{([^}]*)\}' % title, block)
            if not m:
                continue
            d = dict(re.findall(r'(?<![-\w])(top|left):([^;]+)', m.group(1)))
            if 'top' in d and 'left' in d:
                out.append('%s{#s072903 .%s{top:calc(%s - 24px);left:%s}}' % (media, label, d['top'], d['left']))
    return '\n'.join(out)


def lang_css(lang):
    return LANG_CSS.get(lang, '').replace('#s', 'html[lang="%s"] #s' % lang)


def all_lang_css():
    return _labels_above_titles()
