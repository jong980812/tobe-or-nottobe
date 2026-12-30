#!/usr/bin/env python3
"""Builds the page from the hero plus the sections below it (abstract to Diagnosing).
   Usage, from the repo root:  python3 drafts/build_drafts.py drafts/hero.html drafts index.html
   Reads the hero-only page (drafts/hero.html) and writes index.html (the "cover" layout) and,
   in drafts/, v1-cover.html plus three earlier layout options (v1-story, v2-pinned, v3-sheet).
   Edit hero.html or this file, not index.html. Every number comes from the paper's final source."""
import sys, os, html
SRC, OUT = sys.argv[1], sys.argv[2]
SITE = sys.argv[3] if len(sys.argv) > 3 else None   # where to write the real page
INK, ORANGE, TINT = '#15223B', '#F4683A', '#D5E2F8'
# One colour per idea, used the same way in every figure:
# orange = the object (and Reappear), slate = Empty, blue = the encoder / what was seen, violet = the predictor / what is predicted,
# green = possible or right, red = impossible or wrong.
BLUE, VIOLET, SLATE, GREEN, RED = '#2F6FEB', '#7B57E0', '#B4C0D6', '#1F8A4C', '#C81E36'

# ------------------------------------------------------------------ pictograms
def frame(x, y, state, w=104, edge=INK, ew=2, dash=None):
    """One video frame: ground line, screen, and the ball in some state."""
    s = w / 120
    g = [f'<g transform="translate({x},{y}) scale({s:.3f})">',
         '<rect width="120" height="76" rx="8" fill="#fff"/>',
         f'<path d="M1 56H119V68a7 7 0 0 1-7 7H8a7 7 0 0 1-7-7Z" fill="{TINT}"/>',
         f'<path d="M1 56H119" stroke="{INK}" stroke-width="2.5"/>']
    ball = lambda cx, cy=46.5: f'<circle cx="{cx}" cy="{cy}" r="8" fill="{ORANGE}" stroke="{INK}" stroke-width="2.5"/>'
    if state == 'far': g.append(ball(15))
    if state == 'near': g.append(ball(34))
    if state == 'out': g.append(ball(98))
    if state == 'half': g.append(ball(45))     # going in: the screen is drawn later, so it covers half of the ball
    if state == 'peek': g.append(ball(77))     # coming out
    if state == 'out2': g.append(ball(107))
    if state == 'fly': g.append(ball(96, 20) + f'<path d="M76 34Q82 22 86 20" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="3 3"/>')
    if state == 'ghost': g.append(f'<circle cx="98" cy="46.5" r="8" fill="none" stroke="{INK}" stroke-width="2.5" stroke-dasharray="4.4 3"/>')
    if state != 'noscreen': g.append(f'<rect x="50" y="20" width="22" height="42" rx="2.5" fill="{INK}"/>')
    else: g.append(ball(60))
    d = f' stroke-dasharray="{dash}"' if dash else ''
    g.append(f'<rect x="1" y="1" width="118" height="74" rx="7" fill="none" stroke="{edge}" stroke-width="{ew}"{d}/></g>')
    return ''.join(g)

def scenario(ctx, pos, imp, label):
    f = ''.join(frame(i * 112, 62, st) for i, st in enumerate(ctx))
    f += frame(404, 12, pos) + frame(404, 112, imp)
    f += (f'<path d="M340 95H366M366 95V45H392M366 95V145H392" fill="none" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
          f'<path d="M386 39l8 6-8 6M386 139l8 6-8 6" fill="none" stroke="{INK}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    f += ('<text x="164" y="150" class="l">Context: what the model sees</text>'
          '<text x="456" y="8" class="l">Possible</text><text x="456" y="198" class="l">Impossible</text>')
    return f'<svg viewBox="0 -6 510 210" role="img" aria-label="{label}">{f}</svg>'

SC_RE = scenario(['far', 'near', 'hidden'], 'out', 'ghost',
                 'Reappear scenario. Context: a ball rolls behind a screen and is hidden. Possible future: it rolls out. Impossible future: it never does.')
SC_EM = scenario(['hidden', 'hidden', 'hidden'], 'hidden', 'out',
                 'Empty scenario. Context: a screen and no ball. Possible future: still no ball. Impossible future: a ball appears.')

# ------------------------------------------------------------------ charts
def bar(x, y0, w, v, style, H, lab=None):
    h = max(2.5, v / 100 * H); y = y0 - h
    a = {'ball': f'fill="{ORANGE}" stroke="{INK}" stroke-width="2.5"', 'ink': f'fill="{INK}"',
         'line': f'fill="#fff" stroke="{INK}" stroke-width="2.5"',
         'ghost': f'fill="none" stroke="{INK}" stroke-width="2.5" stroke-dasharray="7 4.4"',
         'empty': f'fill="{SLATE}" stroke="{INK}" stroke-width="2.5"', 'enc': f'fill="{BLUE}" stroke="{INK}" stroke-width="2.5"',
         'pred': f'fill="{VIOLET}" stroke="{INK}" stroke-width="2.5"', 'predlite': f'fill="#D9CEFA" stroke="{INK}" stroke-width="2.5"',
         'ballghost': f'fill="#FDE3D8" stroke="{INK}" stroke-width="2.5" stroke-dasharray="7 4.4"'}[style]
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h:.1f}" rx="3" {a}/>'
            f'<text x="{x + w / 2:.1f}" y="{y - 7:.1f}" class="v">{lab or v}</text>')

def bars(groups, styles, label, W=520, H=150, top=26, chance=None, bw=36, gap=6, supers=None, each=False):
    """each=True: one bar per group, and styles gives one style per group instead of one per series."""
    n, m = len(groups), 1 if each else len(styles); PW = W - (58 if chance is not None else 0); gw = PW / n; y0 = top + H; o = []
    for i, (lab, vals) in enumerate(groups):
        cx = gw * (i + .5); x = cx - (m * bw + (m - 1) * gap) / 2
        for j, v in enumerate(vals): o.append(bar(x + j * (bw + gap), y0, bw, v, styles[i if each else j], H))
        o.append(f'<text x="{cx:.1f}" y="{y0 + 22}" class="l">{lab}</text>')
    if chance is not None:
        yc = y0 - chance / 100 * H
        o.insert(0, f'<line x1="0" x2="{PW}" y1="{yc}" y2="{yc}" stroke="{INK}" stroke-width="1.2" opacity=".4"/>')
        o.append(f'<text x="{PW + 8}" y="{yc - 2}" class="s">chance</text><text x="{PW + 8}" y="{yc + 13}" class="s">50%</text>')
    o.append(f'<path d="M0 {y0}H{PW}" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>')
    bottom = 32
    if supers:
        for (a, b, t) in supers:
            x1, x2 = gw * a + 14, gw * b - 14
            o.append(f'<path d="M{x1} {y0 + 36}H{x2}" stroke="{INK}" stroke-width="1.2" opacity=".4"/><text x="{(x1 + x2) / 2}" y="{y0 + 56}" class="l">{t}</text>')
        bottom = 64
    return f'<svg viewBox="0 0 {W} {y0 + bottom}" role="img" aria-label="{label}">{"".join(o)}</svg>'

ASYM = bars([('V-JEPA 2-h', [12.8, 93.7]), ('V-JEPA 2.1-g', [16.7, 97.2]), ('DINO-Foresight', [25.2, 83.2]), ('Cosmos-4B', [19.6, 85.5])],
            ['ball', 'ink'], chance=50,
            label='Pairwise accuracy. Reappear: V-JEPA 2-h 12.8, V-JEPA 2.1-g 16.7, DINO-Foresight 25.2, Cosmos-4B 19.6. Empty: 93.7, 97.2, 83.2, 85.5. Chance is 50.')
TIMING = bars([('No occluder', [100.0]), ('Back early', [91.2]), ('Back midway', [86.3]), ('Still hidden', [2.9])],
              ['ball'], chance=50, bw=56, supers=[(0, 3, 'Visible when the context ends'), (3, 4, 'Hidden')],
              label='Reappear accuracy of V-JEPA 2 on ToBeSyn-P by timing. No occluder 100, reappears early 91.2, reappears midway 86.3, still hidden when the context ends 2.9.')
PROBE = bars([('Shape', [99, 94]), ('Color', [95, 88]), ('Shape', [98, 45]), ('Color', [83, 9])], ['ink', 'line'],
             supers=[(0, 2, 'Object never hidden'), (2, 4, 'Hidden when the context ends')],
             label='Probe accuracy. Object never hidden: encoder shape 99, predictor shape 94, encoder color 95, predictor color 88. Hidden when the context ends: encoder shape 98, predictor shape 45, encoder color 83, predictor color 9.')

def retrieval():
    W, H, top = 520, 150, 26; y0 = top + H; gw = W / 3; o = []
    for i, (v, st, fr, lab) in enumerate([(88.0, 'ink', 'ghost', 'It is gone'), (5.9, 'line', 'fly', 'It moves some other way'), (6.1, 'ball', 'out', 'It rolls out')]):
        cx = gw * (i + .5)
        o.append(bar(cx - 34, y0, 68, v, st, H, lab=f'{v}%'))
        o.append(frame(cx - 52, y0 + 14, fr) + f'<text x="{cx:.1f}" y="{y0 + 102}" class="l">{lab}</text>')
    o.append(f'<path d="M0 {y0}H{W}" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>')
    return (f'<svg viewBox="0 0 {W} {y0 + 110}" role="img" aria-label="Which future the prediction is closest to, averaged over four models. '
            f'The object is gone: 88.0 percent. Some other motion: 5.9 percent. The true continuation: 6.1 percent.">{"".join(o)}</svg>')
RETR = retrieval()

# ------------------------------------------------------------------ task schematic: watch, predict, compare in feature space
def arrow(x1, y1, x2, y2):
    h = (f'M{x2 - 9} {y2 - 7}L{x2} {y2}L{x2 - 9} {y2 + 7}' if y1 == y2 else f'M{x2 - 7} {y2 - 9}L{x2} {y2}L{x2 + 7} {y2 - 9}')
    return f'<path d="M{x1} {y1}L{x2} {y2}{h}" fill="none" stroke="{INK}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'

def task(tall=False):
    ctx = ''.join(frame(i * 128, 0, st, 120) for i, st in enumerate(['far', 'near', 'hidden'])) + '<text x="188" y="100" class="l">Context clip</text>'
    model = f'<rect width="150" height="84" rx="12" fill="{INK}"/><text x="75" y="48" class="m">World model</text>'
    P, Q, I = (118, 152), (196, 106), (246, 238)
    panel = (f'<rect x="1" y="1" width="426" height="298" rx="13" fill="#fff" stroke="{INK}" stroke-width="2"/>'
             '<text x="22" y="36" class="t st">Which real future is its prediction closer to?</text>'
             '<text x="22" y="57" class="s">Compared as features, not as pixels.</text>'
             f'<path d="M{P[0]} {P[1]}L{Q[0]} {Q[1]}M{P[0]} {P[1]}L{I[0]} {I[1]}" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>'
             f'<circle cx="{Q[0]}" cy="{Q[1]}" r="11" fill="{ORANGE}" stroke="{INK}" stroke-width="2.5"/>'
             f'<circle cx="{I[0]}" cy="{I[1]}" r="11" fill="{INK}"/>'
             f'<circle cx="{P[0]}" cy="{P[1]}" r="11" fill="#fff" stroke="{INK}" stroke-width="3.5"/>'
             + frame(232, 74, 'out', 96) + '<text x="280" y="153" class="l">Possible future</text>'
             + frame(282, 208, 'ghost', 96) + '<text x="330" y="287" class="l">Impossible future</text>'
             + f'<text x="{P[0] - 19}" y="{P[1] + 5}" class="l en">Prediction</text>'
             '<text x="146" y="116" class="s en">small surprise</text><text x="170" y="212" class="s en">large surprise</text>')
    lab = ('The model watches a clip, then predicts what comes next. The prediction is compared, in feature space, with a possible future and an '
           'impossible future. The distance to each is the surprise. Here the possible future is closer.')
    if tall:
        return (f'<svg class="tallonly" viewBox="0 0 428 668" role="img" aria-label="{lab}">'
                f'<text x="214" y="18" class="t">The model watches a clip</text><g transform="translate(26 32)">{ctx}</g>{arrow(214, 146, 214, 172)}'
                f'<text x="214" y="200" class="t">and predicts the future.</text><g transform="translate(139 214)">{model}</g>{arrow(214, 310, 214, 352)}'
                f'<g transform="translate(0 366)">{panel}</g></svg>')
    return (f'<svg class="wideonly" viewBox="0 0 1064 300" role="img" aria-label="{lab}">'
            f'<text x="188" y="76" class="t">The model watches a clip</text><g transform="translate(0 104)">{ctx}</g>{arrow(390, 142, 426, 142)}'
            f'<text x="515" y="76" class="t">and predicts the future.</text><g transform="translate(440 100)">{model}</g>{arrow(600, 142, 626, 142)}'
            f'<g transform="translate(636 0)">{panel}</g></svg>')
TASK = task() + task(True)

# ------------------------------------------------------------------ one placeholder tile per benchmark
def tile(kind):
    g = [f'<rect width="120" height="76" rx="8" fill="#fff"/><path d="M1 56H119V68a7 7 0 0 1-7 7H8a7 7 0 0 1-7-7Z" fill="{TINT}"/><path d="M1 56H119" stroke="{INK}" stroke-width="2.5"/>']
    o = f'fill="{ORANGE}" stroke="{INK}" stroke-width="2.5"'
    if kind in ('p', 'real'): g.append(f'<circle cx="28" cy="46.5" r="8" {o}/>')
    if kind == 'r': g.append(f'<rect x="19" y="33" width="15" height="12" rx="3.5" {o}/><rect x="13" y="40" width="30" height="11" rx="3.5" {o}/>'
                             f'<circle cx="20" cy="52" r="3.6" fill="{INK}"/><circle cx="36" cy="52" r="3.6" fill="{INK}"/>')
    if kind == 'robot': g.append(f'<rect x="21" y="41" width="14" height="14" rx="2.5" {o}/>')
    if kind in ('p', 'r'): g.append(f'<rect x="50" y="20" width="22" height="42" rx="2.5" fill="{INK}"/>')
    if kind == 'real': g.append(f'<path d="M54 32C54 15 74 15 74 32" fill="none" stroke="{INK}" stroke-width="2.5"/><path d="M48 30H80L75 60a3 3 0 0 1-3 2H56a3 3 0 0 1-3-2Z" fill="{INK}"/>')
    if kind == 'robot': g.append(f'<path d="M64 1V26" stroke="{INK}" stroke-width="9"/><rect x="46" y="24" width="36" height="9" rx="2.5" fill="{INK}"/>'
                                 f'<rect x="46" y="28" width="8" height="30" rx="2.5" fill="{INK}"/><rect x="74" y="28" width="8" height="30" rx="2.5" fill="{INK}"/>')
    g.append(f'<rect x="1" y="1" width="118" height="74" rx="7" fill="none" stroke="{INK}" stroke-width="2"/>')
    return f'<svg viewBox="0 0 120 76" aria-hidden="true">{"".join(g)}</svg>'
BENCH = [('p', 'ToBeSyn-P', 'Primitive shapes'), ('r', 'ToBeSyn-R', 'Realistic objects'), ('real', 'ToBeReal', 'Natural videos'), ('robot', 'ToBeRobot', 'Simulated robot manipulation')]

# ------------------------------------------------------------------ four models, as rows; the Reappear column widens into the retrieval panel
MODELS = [('V-JEPA 2.1-g', 16.7, 97.2), ('DINO-Foresight', 25.2, 83.2), ('Cosmos-4B', 19.6, 85.5), ('V-JEPA 2-h', 12.8, 93.7)]   # the model we take apart goes last, next to the zoom
def found():
    def row(m, a, b):
        main = m == 'V-JEPA 2-h'
        return (f'<div class="rr{" main" if main else ""}" role="row"><span role="rowheader">{m}{"<small>taken apart below</small>" if main else ""}</span>'
                f'<div class="c" role="cell"><div class="tr"><i class="b ball" style="width:{a}%"></i><em>{a}</em></div></div>'
                f'<div class="c" role="cell"><div class="tr"><i class="b ink" style="width:{b}%"><em>{b}</em></i></div></div></div>')
    ax = '<div class="ax"><small>0</small><small>chance, 50%</small><small>100%</small></div>'
    pic = lambda st: f'<svg viewBox="0 0 120 76" aria-hidden="true">{frame(0, 0, st, 120)}</svg>'
    rt = ''.join(f'<div class="rtr" role="row">{pic(st)}<span role="rowheader">{lab}</span><div class="tr" role="cell">'
                 + (f'<i class="b ink" style="width:{v}%"><em>{v}%</em></i>' if v > 50 else f'<i class="b {c}" style="width:{v}%"></i><em>{v}%</em>') + '</div></div>'
                 for v, c, st, lab in [(88.0, 'ink', 'ghost', 'It is gone'), (5.9, 'line', 'fly', 'It moves some other way'), (6.1, 'ball', 'out', 'It rolls out')])
    return ('<div class="found"><div class="res"><p class="note">Pairwise accuracy in percent, averaged over ToBeSyn-P, ToBeSyn-R and ToBeReal.</p>'
            '<div role="table" aria-label="Pairwise accuracy of four models on Reappear and Empty">'
            '<div class="rr rh" role="row"><span role="columnheader"><span class="sr">Model</span></span>'
            '<div role="columnheader"><b>Reappear</b><small>The hidden object should come back.</small></div>'
            '<div role="columnheader"><b>Empty</b><small>Nothing should appear.</small></div></div>'
            f'<div class="rr rf" aria-hidden="true"><span></span><div>{ax}</div><div>{ax}</div></div>'
            f'{"".join(row(*m) for m in MODELS)}</div></div>'
            '<div class="retr"><h3>What do they expect instead? That it is gone.</h3>'
            '<p>Each prediction picks the nearest of several futures.</p>'
            f'<div class="rt" role="table" aria-label="Which future the prediction is nearest to">{rt}</div>'
            '<p class="note">Averaged over the four models.</p></div></div>')

def blocks():
    o = []; s, g, y = 36, 6, 52
    for i in range(8):
        x = i * (s + g); last = i == 7
        o.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="5" fill="{INK if last else "#fff"}" stroke="{INK}" stroke-width="2.5"/>'
                 f'<text x="{x + s / 2}" y="{y + 24}" class="l" fill="{"#fff" if last else INK}">{i + 1}</text>')
    fx = 8 * (s + g) + 16
    for i in range(4):
        o.append(f'<rect x="{fx + i * (s + g)}" y="{y}" width="{s}" height="{s}" rx="5" fill="none" stroke="{INK}" stroke-width="2.5" stroke-dasharray="6 4"/>')
    x8 = 7 * (s + g) + s / 2
    o.append(f'<path d="M{fx + 78} {y - 6}C{fx + 60} 6 {x8 + 24} 6 {x8 + 4} {y - 10}" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
             f'<path d="M{x8 + 15} {y - 13}L{x8 + 3} {y - 9}L{x8 + 9} {y - 21}" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(f'<text x="{4 * (s + g) - g / 2}" y="{y + s + 24}" class="l">Context blocks, seen</text>'
             f'<text x="{fx + 2 * (s + g) - g / 2}" y="{y + s + 24}" class="l">Future, to predict</text>'
             f'<text x="{x8 - 30}" y="14" class="s" text-anchor="end">most of the attention lands on the last block</text>')
    return ('<svg viewBox="0 0 520 124" role="img" aria-label="Eight context blocks and four future blocks. When predicting the future, '
            f'most of the attention goes to the eighth and last context block.">{"".join(o)}</svg>')
BLOCKS = blocks()
STAT = '<p class="stat"><b>2.9%</b><i aria-hidden="true"></i><b>67.6%</b></p>'
INFER = ('<table class="tbl"><caption class="sr">Reappear accuracy of V-JEPA 2 with all weights frozen</caption>'
         '<thead><tr><th scope="col">Reappear accuracy</th><th scope="col">Original</th><th scope="col">Autoregressive-style</th></tr></thead><tbody>'
         '<tr><th scope="row">ToBeSyn-P <span>primitive shapes</span></th><td>2.9%</td><td><b>99.0%</b></td></tr>'
         '<tr><th scope="row">ToBeSyn-R <span>realistic objects</span></th><td>5.9%</td><td><b>99.0%</b></td></tr>'
         '<tr><th scope="row">ToBeReal <span>natural videos</span></th><td>29.5%</td><td><b>34.7%</b> <span>still below chance</span></td></tr></tbody></table>')

KEY = lambda *items: '<p class="key">' + ''.join(f'<span><i class="sw {c}"></i>{t}</span>' for c, t in items) + '</p>'

# ------------------------------------------------------------------ content
ABSTRACT = ('Infants expect a ball to continue to exist after it rolls behind a box. Yet we find that video world models often favor futures in which hidden objects disappear, a tendency we call <strong>absence bias</strong>.',
 'To diagnose this failure, we introduce ToBeBench, a suite of four benchmarks spanning synthetic scenes, natural videos, and simulated robot manipulation. When the context ends with the object occluded, shape and color remain decodable from V-JEPA 2’s context representations but are less accessible in its predictions. Attention interventions implicate reliance on the final context block and insufficient use of earlier object information. With both the encoder and the predictor frozen, changing the future prediction scheme to an autoregressive-style one substantially reduces absence bias on the synthetic benchmarks.',
 'Building on these findings, we train an autoregressive rollout predictor (ARP) on natural videos with a frozen encoder. We then post-train ARP on synthetic possible-impossible future pairs, supplementing possible-future prediction with a surprise-margin loss that penalizes low prediction error for impossible futures. Using a synthetic post-training dataset containing only 2.8% as many videos as ARP’s natural-video training corpus, we improve reappearance accuracy on ToBeReal from 36.8% to 71.6%. Across ToBeBench, IntPhys, and IntPhys 2 the complete recipe achieves the highest benchmark-averaged harmonic mean of reappearance and empty-scene accuracies among the evaluated models (86.0%, versus 37.7% for Cosmos-4B).')

# each step: id, headline, paragraphs, figure html, caption, key numbers (for the sheet)
STEPS = [
 dict(id='test', h='The test: one clip, two futures',
      p=['Each test gives the model one context clip and two futures, one possible and one impossible. We measure how surprised the model is by each, as its prediction error. The model is right when the impossible future surprises it more, so chance is 50%.',
         'In <strong>Reappear</strong>, an object is visible, then fully hidden when the context ends. It should come back. In <strong>Empty</strong>, there was never an object, so none should appear.'],
      fig=f'<div class="pair"><div><h4>Reappear</h4>{SC_RE}</div><div><h4>Empty</h4>{SC_EM}</div></div>',
      cap='ToBeBench has four parts: ToBeSyn-P (primitive shapes), ToBeSyn-R (realistic objects), ToBeReal (natural videos) and ToBeRobot (simulated robot pick-and-place).',
      nums=[('4', 'benchmarks in ToBeBench'), ('50%', 'chance')]),
 dict(id='asym', h='Four models, the same mistake',
      p=['All four models score below chance when the hidden object should reappear, between 12.8% and 25.2%. All four score far above chance on the empty scene, between 83.2% and 97.2%.',
         'They are good at expecting nothing. That is the bias.'],
      fig=KEY(('ball', 'Reappear'), ('ink', 'Empty')) + ASYM,
      cap='Pairwise accuracy, averaged over ToBeSyn-P, ToBeSyn-R and ToBeReal.',
      nums=[('12.8–25.2%', 'Reappear, below chance'), ('83.2–97.2%', 'Empty')]),
 dict(id='retr', h='They do not get the motion wrong. They expect nothing.',
      p=['A low score could also mean the model expects the object, but somewhere else. So we let each prediction pick the closest of several futures: the true continuation, other motions such as flying upward, and disappearance.',
         'Disappearance is picked 88.0% of the time.'],
      fig=RETR, cap='Share of predictions closest to each candidate future, averaged over the four models.',
      nums=[('88.0%', 'pick “it is gone”'), ('6.1%', 'pick what really happens')]),
 dict(id='probe', h='The model still knows the ball. Its prediction does not.',
      p=['Inside V-JEPA 2, we read the object’s shape and color out of two places. From what the encoder saw, the hidden object is still there: 98% for shape, 83% for color.',
         'From what the predictor expects next, it is mostly gone: 45% for shape, 9% for color.'],
      fig=KEY(('ink', 'Encoder, what it saw'), ('line', 'Predictor, what it expects')) + PROBE,
      cap='Attentive-probe accuracy for V-JEPA 2 on ToBeSyn-P.',
      nums=[('98% → 45%', 'shape, seen vs. predicted'), ('83% → 9%', 'color')]),
 dict(id='timing', h='Being hidden is fine. Being hidden at the last moment is not.',
      p=['If the object comes back into view before the context ends, the model predicts well: 91.2% when it reappears early, 86.3% midway.',
         'If it is still hidden when the context ends, accuracy falls to 2.9%.'],
      fig=KEY(('ball', 'Reappear')) + TIMING,
      cap='V-JEPA 2 on ToBeSyn-P. Empty accuracy is 100% in all four cases.',
      nums=[('2.9%', 'still hidden at the end'), ('91.2%', 'reappears early')]),
 dict(id='attn', h='The predictor leans on the last thing it saw',
      p=['When it predicts the future, the predictor puts most of its attention on the final context block, where the object is hidden. Blocking that one block drops accuracy to near zero. Blocking any earlier block barely matters.',
         'Pointing its attention back at earlier frames, where the object was visible, raises Reappear accuracy from 2.9% to 67.6% with no retraining. This uses the true object location, so it is a diagnosis and not a fix.'],
      fig=BLOCKS + STAT, cap='V-JEPA 2 on ToBeSyn-P. Reappear accuracy before and after redirecting attention.',
      nums=[('2.9% → 67.6%', 'after redirecting attention')]),
 dict(id='infer', h='More training does not fix it. Predicting step by step helps, but not on real video.',
      p=['Further training on natural and occlusion-specific videos did not consistently reduce the bias.',
         'Changing how the model predicts did. With every weight frozen, we give the predictor context that reflects only past frames and roll the future out one block at a time. On synthetic scenes the bias almost disappears. On real videos the model is still below chance.'],
      fig=INFER, cap='V-JEPA 2, all weights frozen. Only the way it predicts the future changes.',
      nums=[('99.0%', 'synthetic, step by step'), ('34.7%', 'real video, still below chance')]),
]
NEXT = ('<section class="next" aria-label="Mitigating"><svg viewBox="0 0 560 110" aria-hidden="true"><text x="280" y="84" text-anchor="middle">Mitigating</text></svg>'
        '<p>The next section is not written yet.</p></section>')

fig = lambda s: f'<figure class="fig">{s["fig"]}<figcaption>{s["cap"]}</figcaption></figure>'
paras = lambda s: ''.join(f'<p>{x}</p>' for x in s['p'])
abstract = lambda: ''.join(f'<p>{x}</p>' for x in ABSTRACT)

# ------------------------------------------------------------------ shared css / js
CSS = r'''
/* ===== Drafts: below the hero ===== */
.hero{min-height:min(88svh,880px)}   /* the next section peeks over the fold */
.top{position:fixed;inset:0 0 auto;z-index:5;display:flex;align-items:center;justify-content:space-between;gap:16px;height:54px;padding:0 clamp(16px,4vw,64px);
  background:var(--paper);border-bottom:1.5px solid var(--ink);transform:translateY(-102%);transition:transform .25s}
.top.on{transform:none}
.top b{font-weight:800;font-size:17px;letter-spacing:-.02em;white-space:nowrap}
.top nav{display:flex;gap:6px}
.top a{font-weight:600;font-size:14px;line-height:1;color:var(--ink);text-decoration:none;padding:9px 11px;border:1.5px solid var(--ink);border-radius:8px}
.top a[data-soon]{border-style:dashed}
@media(max-width:600px){.top b{font-size:15px}.top a{font-size:13px;padding:8px 7px}.top nav{gap:4px}}
@media(prefers-reduced-motion:reduce){.top{transition:none}}
.sec{font-weight:800;font-size:clamp(36px,4.4vw,64px);line-height:1;letter-spacing:-.035em}
/* Figures sit on the same mist panel as the video */
.fig{margin:0;background:var(--mist);border-radius:14px;padding:clamp(18px,2.6vw,34px)}
.fig svg{display:block;width:100%;height:auto;overflow:visible}
.fig text{font-family:var(--sans);fill:var(--ink)}
.fig .v{font-weight:700;font-size:15px;text-anchor:middle}
.fig .l{font-weight:600;font-size:13.5px;text-anchor:middle}
.fig .s{font-weight:500;font-size:12.5px}
.fig .halo{paint-order:stroke;stroke:var(--mist);stroke-width:6px;stroke-linejoin:round}
.fig figcaption{font-size:14px;line-height:1.4;color:var(--muted);margin-top:16px;text-align:center;text-wrap:balance}
.key{display:flex;flex-wrap:wrap;justify-content:center;gap:4px 20px;font-weight:600;font-size:14px;margin-bottom:10px}
.key span{display:inline-flex;align-items:center;gap:7px}
.sw{width:15px;height:15px;border-radius:3px;border:2px solid var(--ink)}
.sw.ball{background:#F4683A}.sw.ink{background:var(--ink)}.sw.line{background:#fff}.sw.ghost{border-style:dashed}
.pair{display:grid;gap:30px;max-width:540px;margin:0 auto}
.pair h4{margin:0 0 10px;font-size:16px;font-weight:700;text-align:center}
.stat{display:flex;align-items:center;justify-content:center;gap:16px;margin-top:22px;font-size:clamp(34px,4vw,52px);line-height:1;letter-spacing:-.03em}
.stat b{font-weight:800}
.stat i{width:44px;height:14px;background:linear-gradient(var(--ink),var(--ink)) 0 50%/36px 3px no-repeat;position:relative}
.stat i::after{content:"";position:absolute;right:2px;top:1px;width:10px;height:10px;border:solid var(--ink);border-width:3px 3px 0 0;transform:rotate(45deg)}
.tbl{width:100%;border-collapse:collapse;font-size:16px}
.tbl th,.tbl td{padding:12px 10px;text-align:right;border-bottom:1.5px solid var(--ink)}
.tbl thead th{font-size:14px;font-weight:600;border-bottom-width:2.5px}
.tbl th:first-child{text-align:left}.tbl tbody th{font-weight:700}
.tbl tbody tr:last-child>*{border-bottom:0}
.tbl span{display:block;font-weight:500;font-size:13px;color:var(--muted)}
.tbl b{font-weight:800;font-size:19px}
/* "Mitigating" is not there yet, so it is dashed */
.next{text-align:center;padding:clamp(70px,9vw,130px) 20px}
.next svg{display:block;width:min(560px,100%);height:auto;margin:0 auto;overflow:visible}
.next text{font:800 88px/1 var(--sans);letter-spacing:9px;fill:var(--paper);stroke:var(--ink);stroke-width:5.4;stroke-dasharray:7.2 4.4;stroke-linejoin:round;paint-order:stroke fill}
.next p{color:var(--muted);font-size:15px;margin-top:6px}
'''
TOP = ('<div class="top" id="top"><b>To be or not to be?</b><nav aria-label="Paper links (placeholders)">'
       '<a href="#" data-soon>Paper</a><a href="#" data-soon>arXiv</a><a href="#" data-soon>Code</a><a href="#" data-soon>ToBeBench</a></nav></div>')
JS = r'''<script>
(()=>{const top=document.getElementById('top');
new IntersectionObserver(([e])=>{const on=!e.isIntersecting;top.classList.toggle('on',on);top.inert=!on},{threshold:.12}).observe(document.querySelector('.hero'));
const nav=document.getElementById('steps');
if(nav){const links=[...nav.querySelectorAll('a[href^="#s"]')];nav.inert=true;
new IntersectionObserver(([e])=>{const on=!e.isIntersecting;nav.classList.toggle('on',on);nav.inert=!on},{threshold:.12}).observe(document.querySelector('.hero'));
links.forEach(a=>new IntersectionObserver(([e])=>{if(e.isIntersecting)links.forEach(l=>l===a?l.setAttribute('aria-current','step'):l.removeAttribute('aria-current'))},
  {rootMargin:'-45% 0px -45% 0px'}).observe(document.querySelector(a.getAttribute('href'))))}
const steps=[...document.querySelectorAll('.scrolly .step')];if(!steps.length)return;
const figs=[...document.querySelectorAll('.pin .pf')];
const show=i=>{figs.forEach((f,k)=>f.classList.toggle('on',k===i));steps.forEach((s,k)=>s.classList.toggle('on',k===i))};
show(0);
new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting)show(steps.indexOf(e.target))})},{rootMargin:'-48% 0px -48% 0px'}).observe&&
steps.forEach(s=>new IntersectionObserver(es=>{if(es[0].isIntersecting)show(steps.indexOf(s))},{rootMargin:'-48% 0px -48% 0px'}).observe(s));
})();
</script>'''

# ------------------------------------------------------------------ V1: one column, read top to bottom
V1_CSS = r'''
/* V1. One column. Each finding is a sentence, then its evidence. */
.doc{max-width:820px;margin:0 auto;padding:0 20px}
.abs{padding-top:clamp(40px,6vw,84px)}
.abs .sec,.dia .sec{text-align:center}
.abs p{font-size:clamp(17px,1.35vw,19px);line-height:1.6;margin:1em auto 0;max-width:660px}
.abs p:first-of-type{font-size:clamp(21px,2vw,27px);line-height:1.38;margin-top:28px;text-wrap:pretty}
.dia{padding-top:clamp(84px,11vw,150px)}
.dia>p{text-align:center;font-size:clamp(18px,1.5vw,21px);margin:18px auto 0;max-width:30em;text-wrap:balance}
.find{margin-top:clamp(72px,9vw,120px)}
.find h3{font-weight:800;font-size:clamp(26px,3vw,40px);line-height:1.1;letter-spacing:-.025em;text-align:center;text-wrap:balance;max-width:20em;margin:0 auto 26px}
.find .txt p{font-size:clamp(17px,1.35vw,19px);line-height:1.55;max-width:660px;margin:1em auto 0}
.find .fig{margin-bottom:26px}
'''
def v1():
    finds = ''.join(f'<article class="find" id="{s["id"]}"><h3>{s["h"]}</h3>{fig(s)}<div class="txt">{paras(s)}</div></article>' for s in STEPS)
    return V1_CSS, (f'<div class="doc"><section class="abs" aria-labelledby="abs"><h2 class="sec" id="abs">Abstract</h2>{abstract()}</section>'
                    f'<section class="dia" aria-labelledby="dia"><h2 class="sec" id="dia">Diagnosing</h2>'
                    f'<p>Is it only the robot in the cartoon? We asked four video world models the same question.</p>{finds}</section></div>{NEXT}')

# ------------------------------------------------------------------ V2: the figure stays, the text scrolls
V2_CSS = r'''
/* V2. The figure is pinned and changes as the reader scrolls past each finding. */
.abs{max-width:1180px;margin:0 auto;padding:clamp(40px,6vw,84px) clamp(20px,4vw,64px) 0;display:grid;grid-template-columns:minmax(0,.55fr) minmax(0,1fr);gap:clamp(24px,5vw,80px)}
.abs p{font-size:clamp(16.5px,1.25vw,18px);line-height:1.6;margin-top:1em}
.abs p:first-of-type{font-size:clamp(20px,1.9vw,26px);line-height:1.38;margin-top:0;text-wrap:pretty}
.dia{max-width:1320px;margin:0 auto;padding:clamp(84px,11vw,150px) clamp(20px,4vw,64px) 0}
.dia>p{font-size:clamp(18px,1.5vw,21px);margin-top:16px;max-width:30em}
.scrolly{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:clamp(28px,5vw,84px);margin-top:20px}
.pin{position:sticky;top:78px;height:calc(100svh - 102px);display:grid;align-content:center}
.pin .pf{grid-area:1/1;opacity:0;visibility:hidden;transition:opacity .3s,visibility .3s;align-self:center}
.pin .pf.on{opacity:1;visibility:visible}
.step{min-height:74svh;display:flex;flex-direction:column;justify-content:center;opacity:.32;transition:opacity .3s}
.step.on{opacity:1}
.step h3{font-weight:800;font-size:clamp(25px,2.5vw,36px);line-height:1.1;letter-spacing:-.025em;text-wrap:balance}
.step p{font-size:clamp(17px,1.3vw,19px);line-height:1.55;margin-top:.9em;max-width:30em}
.step .fig{display:none}
@media(max-width:940px){
  .abs{grid-template-columns:1fr}
  .scrolly{display:block}.pin{display:none}
  .step{min-height:0;opacity:1;margin-top:64px}.step .fig{display:block;margin-top:22px}
}
@media(prefers-reduced-motion:reduce){.pin .pf,.step{transition:none}}
'''
def v2():
    pins = ''.join(f'<div class="pf">{fig(s)}</div>' for s in STEPS)
    steps = ''.join(f'<article class="step" id="{s["id"]}"><h3>{s["h"]}</h3>{paras(s)}{fig(s)}</article>' for s in STEPS)
    return V2_CSS, (f'<section class="abs" aria-labelledby="abs"><h2 class="sec" id="abs">Abstract</h2><div>{abstract()}</div></section>'
                    f'<section class="dia" aria-labelledby="dia"><h2 class="sec" id="dia">Diagnosing</h2>'
                    f'<p>Is it only the robot in the cartoon? We asked four video world models the same question.</p>'
                    f'<div class="scrolly"><div class="pin" aria-hidden="true">{pins}</div><div class="steps">{steps}</div></div></section>{NEXT}')

# ------------------------------------------------------------------ V3: the whole argument on one sheet
V3_CSS = r'''
/* V3. A ledger. The abstract stays on the left; each finding is one ruled row with its number. */
.sheet{max-width:1320px;margin:0 auto;padding:clamp(40px,6vw,84px) clamp(20px,4vw,64px) 0;display:grid;grid-template-columns:minmax(0,.72fr) minmax(0,1.28fr);gap:clamp(28px,5vw,88px);align-items:start}
.sheet .sec{font-size:clamp(30px,3.2vw,46px)}
.abs{position:sticky;top:78px}
.abs p{font-size:16px;line-height:1.58;margin-top:.9em}
.abs p:first-of-type{font-size:clamp(19px,1.6vw,22px);line-height:1.38;margin-top:20px;text-wrap:pretty}
.dia>p{font-size:18px;margin-top:14px;max-width:30em}
.row{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,.62fr);gap:8px clamp(20px,3vw,44px);padding:26px 0 22px;border-top:2.5px solid var(--ink);margin-top:26px}
.row+.row{margin-top:0;border-top-width:1.5px}
.row h3{font-weight:800;font-size:clamp(20px,1.7vw,24px);line-height:1.15;letter-spacing:-.02em;text-wrap:balance}
.row .txt p{font-size:16px;line-height:1.5;margin-top:.7em}
.nums{display:grid;gap:14px;align-content:start}
.nums b{display:block;font-weight:800;font-size:clamp(28px,2.7vw,40px);line-height:1;letter-spacing:-.03em;white-space:nowrap}
.nums span{display:block;font-size:14px;line-height:1.3;color:var(--muted);margin-top:5px}
.row details{grid-column:1/-1;margin-top:6px}
.row summary{display:inline-block;cursor:pointer;font-weight:600;font-size:14px;padding:8px 12px;border:1.5px solid var(--ink);border-radius:8px;list-style:none}
.row summary::-webkit-details-marker{display:none}
.row details[open] summary{background:var(--ink);color:var(--paper)}
.row details .fig{margin-top:14px}
@media(max-width:940px){.sheet{grid-template-columns:1fr}.abs{position:static}}
@media(max-width:600px){.row{grid-template-columns:1fr}.nums{grid-template-columns:1fr 1fr;margin-top:10px}}
'''
def v3():
    rows = ''.join(
        f'<article class="row" id="{s["id"]}"><div class="txt"><h3>{s["h"]}</h3>{paras(s)}</div>'
        f'<div class="nums">{"".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in s["nums"])}</div>'
        f'<details><summary>Show the figure</summary>{fig(s)}</details></article>' for s in STEPS)
    return V3_CSS, (f'<div class="sheet"><section class="abs" aria-labelledby="abs"><h2 class="sec" id="abs">Abstract</h2>{abstract()}</section>'
                    f'<section class="dia" aria-labelledby="dia"><h2 class="sec" id="dia">Diagnosing</h2>'
                    f'<p>Is it only the robot in the cartoon? We asked four video world models the same question.</p>{rows}</section></div>{NEXT}')

# ------------------------------------------------------------------ Cover + wide: the hook is one full screen, the paper starts on the next
# Shorter copy for this version: the headline makes the claim, one or two sentences give the numbers.
SHORT = {
 'test': 'The model watches one clip, then is shown two futures: one possible, one impossible. It is right when the impossible one surprises it more. Chance is 50%.',
 'asym': 'When a hidden object should reappear, all four models score below chance: 12.8% to 25.2%. On an empty scene they score 83.2% to 97.2%. They are good at expecting nothing.',
 'retr': 'Do they expect the object somewhere else? No. Offered several futures, the prediction lands closest to “it is gone” 88.0% of the time.',
 'probe': 'In V-JEPA 2, what the encoder saw still holds the hidden object: 98% for shape, 83% for color. What the predictor expects next has mostly lost it: 45% and 9%.',
 'timing': 'If the object comes back into view before the clip ends, accuracy is 91.2% or 86.3%. If it is still hidden when the clip ends, it is 2.9%.',
 'attn': 'The predictor puts most of its attention on the last block it saw, where the object is hidden. Pointing it back at earlier frames lifts accuracy from 2.9% to 67.6%, with no retraining.',
 'infer': 'More training did not reliably help. Predicting one block at a time, with every weight frozen, fixes synthetic scenes (99.0%) but not real video (34.7%).',
}
COVER_CSS = r"""
/* The hook is a cover: exactly one screen, closed by a bar that leads to the paper. */
html{scroll-behavior:smooth;scroll-snap-type:y proximity;scroll-padding-top:54px}
.cover{min-height:100svh;display:flex;flex-direction:column;scroll-snap-align:start}
.cover .hero{flex:1;min-height:0;width:100%}
.cover .demo{max-width:max(520px,calc((100svh - 416px)*1.87))}
/* The way down: a tall bar, and the ball itself pointing the way */
.go{display:flex;align-items:center;justify-content:center;gap:16px;min-height:96px;background:var(--ink);color:var(--paper);
  font-weight:800;font-size:clamp(22px,2.1vw,30px);line-height:1;letter-spacing:-.02em;text-decoration:none}
.go i{display:grid;place-items:center;width:50px;height:50px;border-radius:50%;background:#F4683A;border:2.5px solid var(--paper);animation:nudge 1.3s ease-in-out infinite}
.go svg{width:24px;height:24px;fill:none;stroke:var(--ink);stroke-width:2.8;stroke-linecap:round;stroke-linejoin:round}
@keyframes nudge{50%{transform:translateY(8px)}}
@media(hover:hover){.go:hover i{background:var(--paper)}}
.go:focus-visible{outline-offset:-6px;outline-color:var(--paper)}
/* The paper: wide rows, words on the left, evidence on the right. */
.wide{max-width:1280px;margin:0 auto;padding:0 clamp(20px,4vw,64px);scroll-snap-align:start}
.abs{display:grid;grid-template-columns:minmax(0,.4fr) minmax(0,1fr);gap:clamp(20px,5vw,80px);padding-top:clamp(64px,8vw,112px)}
.abs .big{font-size:clamp(23px,2.5vw,34px);line-height:1.28;letter-spacing:-.015em;text-wrap:pretty}
.abs details{margin-top:26px}
.abs summary{display:inline-block;cursor:pointer;font-weight:600;font-size:16px;line-height:1;padding:13px 16px;border:1.5px solid var(--ink);border-radius:9px;list-style:none}
.abs summary::-webkit-details-marker{display:none}
.abs details[open] summary{background:var(--ink);color:var(--paper)}
.abs details p{font-size:clamp(17px,1.3vw,19px);line-height:1.6;margin-top:1em;max-width:40em}
.dia{padding-top:clamp(90px,11vw,160px)}
.dia>p{font-size:clamp(19px,1.7vw,24px);line-height:1.35;margin-top:18px;max-width:28em}
.find{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:clamp(24px,5vw,84px);align-items:center;margin-top:clamp(56px,7.5vw,104px)}
.find h3{font-weight:800;font-size:clamp(27px,2.9vw,42px);line-height:1.06;letter-spacing:-.03em;text-wrap:balance}
.find .txt p{font-size:clamp(18px,1.5vw,22px);line-height:1.45;margin-top:.75em;max-width:25em}
@media(max-width:1020px){html{scroll-snap-type:none}.cover{min-height:0}.go{margin-top:8px}}
@media(max-width:940px){.abs,.find{grid-template-columns:1fr}.find{gap:20px}.find .txt p{max-width:none}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.go i{animation:none}}
"""
GO = '<a class="go" href="#read">Read the findings<i aria-hidden="true"><svg viewBox="0 0 20 20"><path d="M10 3.5v13M4.5 11L10 16.5 15.5 11"/></svg></i></a>'
# ------------------------------------------------------------------ why: one claim, two charts, one strip
def why():
    probe = bars([('Shape', [98, 45]), ('Color', [83, 9])], ['ink', 'line'], W=420, bw=60, gap=8,
                 label='Probe accuracy when the object is hidden as the clip ends. Shape: 98 from what the model saw, 45 from what it predicts. Color: 83 and 9.')
    timing = bars([('No occluder', [100.0]), ('Back early', [91.2]), ('Back midway', [86.3]), ('Still hidden', [2.9])], ['ball'], W=420, bw=50, chance=50,
                  label='Reappear accuracy by when the object is hidden. No occluder 100, back in view early 91.2, back in view midway 86.3, still hidden when the clip ends 2.9.')
    arr = '<svg viewBox="0 0 44 20" aria-hidden="true"><path d="M2 10H40M31 2l9 8-9 8"/></svg>'
    return ('<section class="why" aria-labelledby="why"><h2 class="sec" id="why">Why does it happen?</h2>'
            '<p class="lede">We took V-JEPA 2-h apart. It saw the object. Its prediction leaves it out.</p>'
            '<div class="duo">'
            f'<div class="fig ev"><h3>The object is still in what the model saw.</h3>{KEY(("ink", "What it saw"), ("line", "What it predicts"))}{probe}'
            '<p class="note">How well shape and color can be read out, in percent. The object is hidden when the clip ends.</p></div>'
            f'<div class="fig ev"><h3>It is lost only when the clip ends with the object hidden.</h3>{KEY(("ball", "Reappear accuracy"))}{timing}'
            '<p class="note">When the object comes back into view before the clip ends, the model does fine.</p></div></div>'
            '<div class="fix"><h3>Two changes, no retraining</h3>'
            f'<div><span class="k">Point its attention back at earlier frames</span><b class="n">2.9%{arr}67.6%</b>'
            '<small>This uses the true object location, so it is a test and not a fix.</small></div>'
            f'<div><span class="k">Predict one step at a time</span><b class="n">2.9%{arr}99.0%</b>'
            '<small>On real video it stays below chance: 29.5% to 34.7%.</small></div></div>'
            '<p class="note">V-JEPA 2-h on ToBeSyn-P, except the real-video numbers, which are ToBeReal.</p></section>')

def v1cover():
    rest = ''.join(f'<p>{x}</p>' for x in ABSTRACT[1:])
    duo = (f'<div class="fig"><h3>Reappear</h3><p>An object is in view, then fully hidden when the clip ends. It should come back.</p>{SC_RE}</div>'
           f'<div class="fig"><h3>Empty</h3><p>There was never an object. None should appear.</p>{SC_EM}</div>')
    four = ''.join(f'<div>{tile(k)}<b>{n}</b><span>{d}</span></div>' for k, n, d in BENCH)
    return COVER_CSS + TASK_CSS, (
        f'<div class="wide" id="read"><section class="abs" aria-labelledby="abs"><h2 class="sec" id="abs">Abstract</h2>'
        f'<div><p class="big">{ABSTRACT[0]}</p><details><summary>Read the full abstract</summary>{rest}</details></div></section>'
        f'<section class="blk" aria-labelledby="task"><h2 class="sec" id="task">What’s the task?</h2>'
        f'<p class="lede">A model watches the start of a clip and predicts the rest. It passes when an impossible ending surprises it more than a possible one.</p>'
        f'<figure class="fig">{TASK}</figure></section>'
        f'<section class="blk" aria-labelledby="bench"><h2 class="sec" id="bench">ToBeBench</h2>'
        f'<p class="lede">Two scenarios, four kinds of scenes.</p><div class="duo">{duo}</div><div class="four">{four}</div></section>'
        f'<section class="dia" aria-labelledby="dia"><h2 class="sec" id="dia">Diagnosing</h2>'
        f'<p class="lede">Is it only the robot in the cartoon? We asked four video world models the same question.</p>{found()}<div class="wedge" aria-hidden="true"></div>{why()}</section></div>{NEXT}')

TASK_CSS = r"""
/* Task, data and the first result: full-width blocks, words on top. */
.lede,.dia>.lede{font-size:clamp(19px,1.7vw,24px);line-height:1.35;margin-top:18px;max-width:32em}
.blk{padding-top:clamp(84px,10vw,150px)}
.blk>.fig,.duo{margin-top:clamp(24px,3vw,40px)}
.fig .t{font-weight:700;font-size:16px;text-anchor:middle}
.fig .m{font-weight:700;font-size:16px;text-anchor:middle;fill:#fff}
.fig .st{text-anchor:start}.fig .en{text-anchor:end}
.fig svg.tallonly{display:none}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:clamp(14px,2vw,24px)}
.duo h3{font-weight:800;font-size:clamp(24px,2.4vw,34px);line-height:1.1;letter-spacing:-.025em;text-wrap:balance}
.duo p{font-size:clamp(17px,1.35vw,20px);line-height:1.4;margin:8px 0 20px;max-width:24em}
.four{display:grid;grid-template-columns:repeat(4,1fr);gap:clamp(14px,2vw,24px);margin-top:clamp(14px,2vw,24px)}
.four svg{display:block;width:100%;height:auto;box-sizing:border-box;background:var(--mist);border-radius:14px;padding:clamp(14px,1.8vw,24px)}
.four b{display:block;font-weight:800;font-size:clamp(18px,1.6vw,22px);letter-spacing:-.02em;margin-top:12px}
.four span{display:block;font-size:16px;color:var(--muted);margin-top:2px}
/* Four models. The row of the model we take apart is tinted and widens into the panel below, like a zoom. */
.dia{--g:clamp(20px,3vw,44px)}
.found{--c0:172px;--px:14px;display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:var(--g);margin-top:clamp(28px,3.4vw,48px)}
.note{font-size:14px;line-height:1.4;color:var(--muted)}
.res{align-self:end;margin-left:-16px}
.res>.note{margin:0 0 10px 16px}
.rr{display:grid;grid-template-columns:var(--c0) 1fr 1fr}
.rr>*{position:relative;padding:7px var(--px)}
.rr>:first-child{padding-left:16px;align-self:center;font-weight:700;font-size:clamp(15px,1.3vw,18px);line-height:1.15}
.rh>*{padding-top:0;padding-bottom:6px}
.rh b{display:block;font-weight:800;font-size:clamp(22px,2.3vw,32px);line-height:1.1;letter-spacing:-.025em}
.rh small{display:block;font-size:clamp(14px,1.15vw,16px);line-height:1.3;color:var(--muted);margin-top:4px}
.ax{display:grid;grid-template-columns:1fr auto 1fr;font-size:13.5px;color:var(--muted)}
.ax small{font-size:inherit}.ax small:last-child{text-align:right}
.rf>*{padding-top:6px;padding-bottom:6px}
.rr.main{background:var(--mist);border-radius:14px 14px 0 0;margin-top:8px}
.rr.main>*{padding-top:14px;padding-bottom:18px}
.rr.main small{display:block;font-weight:500;font-size:13.5px;color:var(--muted);margin-top:4px}
.c::before{content:"";position:absolute;left:var(--px);top:0;bottom:0;width:2.5px;background:var(--ink)}
.c::after{content:"";position:absolute;left:calc(var(--px) + (100% - 2*var(--px))/2);top:0;bottom:0;width:1.5px;background:var(--ink);opacity:.35}
.main .c::before,.main .c::after{bottom:18px}
.tr{display:flex;align-items:center;gap:9px;height:36px}
.b{display:block;height:100%;box-sizing:border-box;border-radius:0 4px 4px 0;position:relative;z-index:1;flex:none}
.b.ball{background:#F4683A;border:2.5px solid var(--ink)}
.b.line{background:#fff;border:2.5px solid var(--ink)}
.b.ink{background:var(--ink);color:var(--paper);display:flex;align-items:center;justify-content:flex-end;padding-right:10px}
.tr em{font-style:normal;font-weight:700;font-size:clamp(15px,1.3vw,18px);line-height:1;position:relative;z-index:1}
.c .tr>em{background:var(--paper);padding:2px 0}.main .c .tr>em{background:var(--mist)}
/* What they expect instead: its own outlined card, about all four models */
.retr{align-self:start;border:2px solid var(--ink);border-radius:14px;padding:clamp(18px,2.2vw,30px);margin-bottom:10px}
.retr h3{font-weight:800;font-size:clamp(22px,2.1vw,29px);line-height:1.1;letter-spacing:-.025em;text-wrap:balance}
.retr>p{font-size:clamp(16px,1.25vw,18px);line-height:1.4;margin-top:8px}
.retr>.note{font-size:14px;margin-top:16px}
.rt{display:grid;gap:14px;margin-top:20px}
.rtr{display:grid;grid-template-columns:76px minmax(0,1fr);gap:5px 14px}
.rtr svg{grid-row:1/3;display:block;width:100%;height:auto;align-self:center}
.rtr span{font-weight:600;font-size:16px;line-height:1.2;align-self:end}
.rtr .tr{height:28px}.rtr .b{border-radius:4px}
.wedge{height:clamp(34px,4.6vw,62px);margin:0 -16px;background:var(--mist);clip-path:polygon(0 0,calc((100% - 32px - var(--g))*.57447 + 16px) 0,100% 100%,0 100%)}
/* The panel the row opens into: everything in it is V-JEPA 2-h */
.why{background:var(--mist);margin:0 -16px;border-radius:0 0 14px 14px;padding:clamp(8px,1.2vw,18px) clamp(20px,3.2vw,44px) clamp(22px,3.2vw,44px)}
.why .fig{background:var(--paper)}
.why>.note{margin-top:16px}
.ev h3{font-size:clamp(21px,2vw,28px);min-height:2.2em}
.ev .key{justify-content:flex-start;font-size:15px;margin:16px 0 4px;max-width:none}
.ev .note{font-size:15px;line-height:1.4;color:var(--muted);margin:16px 0 0;max-width:none}
.fix{display:grid;grid-template-columns:1fr 1fr;gap:clamp(18px,2.4vw,30px) clamp(24px,5vw,80px);margin-top:clamp(14px,2vw,24px);
  background:var(--ink);color:var(--paper);border-radius:14px;padding:clamp(22px,3.2vw,44px)}
.fix h3{grid-column:1/-1;font-weight:800;font-size:clamp(22px,2.3vw,32px);line-height:1.1;letter-spacing:-.025em}
.fix .k{display:block;font-weight:600;font-size:clamp(17px,1.45vw,21px);line-height:1.25}
.fix .n{display:flex;align-items:center;gap:.28em;font-weight:800;font-size:clamp(34px,4.4vw,62px);line-height:1;letter-spacing:-.035em;margin-top:10px;white-space:nowrap}
.fix .n svg{width:.72em;height:auto;flex:none;fill:none;stroke:currentColor;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}
.fix small{display:block;font-size:15px;line-height:1.4;opacity:.8;margin-top:12px;max-width:26em}
@media(max-width:900px){
  .found{grid-template-columns:1fr}.res{margin-left:0}.res>.note{margin-left:0}.rr.main{border-radius:14px}
  .wedge{display:none}.why{margin:clamp(40px,8vw,64px) 0 0;border-radius:14px;padding-top:clamp(20px,3.2vw,44px)}
}
@media(max-width:760px){
  .fig svg.wideonly{display:none}.fig svg.tallonly{display:block}
  .duo{grid-template-columns:1fr}.four{grid-template-columns:1fr 1fr}
  .fix{grid-template-columns:1fr}.ev h3{min-height:0}
  .found{--c0:108px;--px:8px}.tr{height:30px;gap:5px}.b.ink{padding-right:5px}
  .rr>:first-child{font-size:13.5px;white-space:nowrap;padding-left:8px}
  .rr.main small{white-space:normal;font-size:12px;line-height:1.2}
  .ax{grid-template-columns:1fr;text-align:center}.ax small:first-child,.ax small:last-child{display:none}
}
"""

# ------------------------------------------------------------------ Poster: the whole paper as five cards. Problem, three whys, fix.
ARR = '<svg viewBox="0 0 44 20" aria-hidden="true"><path d="M2 10H40M31 2l9 8-9 8"/></svg>'
def chain():
    """Four context blocks, then four future blocks predicted one at a time, each from the one before."""
    s, g, y = 36, 6, 34; o = []
    for i in range(4):
        o.append(f'<rect x="{i * (s + g)}" y="{y}" width="{s}" height="{s}" rx="5" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
    fx = 4 * (s + g) + 16
    for i in range(4):
        x = fx + i * (s + g)
        o.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="5" fill="{INK}"/><text x="{x + s / 2}" y="{y + 24}" class="l" style="fill:#fff">{i + 1}</text>')
        x1, x2 = x - g - s / 2 - (10 if i == 0 else 0), x + s / 2
        o.append(f'<path d="M{x1} {y - 5}Q{(x1 + x2) / 2} {y - 30} {x2} {y - 6}" fill="none" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>'
                 f'<path d="M{x2 - 10} {y - 9}L{x2} {y - 5}L{x2 - 2} {y - 16}" fill="none" stroke="{INK}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(f'<text x="{2 * (s + g) - g / 2}" y="{y + s + 22}" class="l">Seen</text>'
             f'<text x="{fx + 2 * (s + g) - g / 2}" y="{y + s + 22}" class="l">Predicted one at a time</text>')
    return ('<svg viewBox="0 0 352 96" role="img" aria-label="Four context blocks, then four future blocks. Each future block is predicted from '
            f'the blocks before it, one at a time.">{"".join(o)}</svg>')

def blocks_small():
    """Eight context blocks and four future ones, with one thick arrow from the future back to the last block seen."""
    s, g, y = 24, 4, 34; o = []
    for i in range(8):
        o.append(f'<rect x="{i * (s + g)}" y="{y}" width="{s}" height="{s}" rx="4" fill="{INK if i == 7 else "#fff"}" stroke="{INK}" stroke-width="2.5"/>')
    fx = 8 * (s + g) + 14
    for i in range(4):
        o.append(f'<rect x="{fx + i * (s + g)}" y="{y}" width="{s}" height="{s}" rx="4" fill="none" stroke="{INK}" stroke-width="2.5" stroke-dasharray="5 3.5"/>')
    x8 = 7 * (s + g) + s / 2
    o.append(f'<path d="M{fx + 54} {y - 6}C{fx + 40} 4 {x8 + 22} 4 {x8 + 4} {y - 9}" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
             f'<path d="M{x8 + 15} {y - 12}L{x8 + 3} {y - 8}L{x8 + 9} {y - 20}" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append(f'<text x="{4 * (s + g) - g / 2}" y="{y + s + 22}" class="l">Seen</text>'
             f'<text x="{fx + 2 * (s + g) - g / 2}" y="{y + s + 22}" class="l">To predict</text>')
    return ('<svg viewBox="0 0 352 84" role="img" aria-label="Eight context blocks and four future blocks. When predicting the future, '
            f'most of the attention goes to the eighth and last context block.">{"".join(o)}</svg>')

POSTER_CSS = r"""
/* Poster: five steps in one centred column. Each is a line of text, then its picture. */
.post{padding-top:clamp(64px,8vw,112px);text-align:center}
.post>.lede{margin-left:auto;margin-right:auto}
.board{display:grid;max-width:820px;margin:clamp(64px,8vw,104px) auto 0}
/* A thin rule between steps */
.card:not(.c5){padding:clamp(56px,7vw,92px) 0}
.card:first-child{padding-top:0}
.card+.card:not(.c5){border-top:1px solid rgba(21,34,59,.28)}
/* Step navigation */
.steps{position:fixed;left:50%;bottom:16px;z-index:5;display:flex;align-items:center;gap:2px;padding:5px;background:var(--paper);border:1.5px solid var(--ink);border-radius:99px;
  transform:translate(-50%,170%);transition:transform .25s}
.steps.on{transform:translate(-50%,0)}
.steps a{display:flex;align-items:center;justify-content:center;gap:7px;height:38px;min-width:38px;border-radius:99px;color:var(--ink);text-decoration:none;font-weight:700;font-size:15px;line-height:1;white-space:nowrap}
.steps a span{display:none;font-weight:600;font-size:14px}
.steps a[aria-current]{background:var(--ink);color:var(--paper);padding:0 15px 0 13px}
.steps a[aria-current] span{display:inline}
.steps .up{border-right:1.5px solid var(--ink);border-radius:99px 0 0 99px;margin-right:3px;padding-right:3px}
.steps svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
@media(hover:hover){.steps a:not([aria-current]):hover{background:var(--mist)}}
@media(prefers-reduced-motion:reduce){.steps{transition:none}}
.k{display:flex;align-items:center;justify-content:center;gap:10px;font-weight:700;font-size:14px;letter-spacing:.06em;text-transform:uppercase}
.k b{display:grid;place-items:center;width:34px;height:34px;border-radius:50%;background:var(--ink);color:var(--paper);font-size:17px;font-weight:800;letter-spacing:0}
.card h3{font-weight:800;font-size:clamp(28px,3.2vw,44px);line-height:1.05;letter-spacing:-.03em;text-wrap:balance;margin-top:16px}
/* Each headline is written to fit one line of the column. The fix has two stages, so it gets two short sentences, one per line. */
.card h3 span{display:block}
.card p{font-size:clamp(17px,1.35vw,20px);line-height:1.45;max-width:32em;margin:14px auto 0;text-wrap:pretty}
.card .fig{margin-top:30px;padding:clamp(22px,3.4vw,44px)}
.card .fig svg{max-width:500px;margin:0 auto}
.card .fig .v{font-weight:800;font-size:18px;paint-order:stroke;stroke:var(--mist);stroke-width:6px;stroke-linejoin:round}   /* a value that sits on the chance line stays readable */
.card .big{display:flex;align-items:center;justify-content:center;gap:.28em;font-weight:800;font-size:clamp(48px,6.2vw,86px);line-height:1;letter-spacing:-.035em;white-space:nowrap;margin-top:28px;max-width:none}
.big svg{width:.72em;height:auto;flex:none;fill:none;stroke:currentColor;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}
/* What a number or a chart measures: ink, and close to the size of the body text */
.card .note{font-size:clamp(16px,1.25vw,18.5px);line-height:1.4;margin-top:12px;color:var(--ink);font-weight:500}
/* The fix is the one framed panel: dark text on the page colour, inside a solid ink line */
.c5{border:2.5px solid var(--ink);border-radius:14px;padding:clamp(36px,5vw,64px) clamp(20px,4vw,48px)}
.c5 .big+p{margin-top:10px}
.stage{margin-top:clamp(36px,4.5vw,52px)}
.tag{display:inline-block;font-weight:700;font-size:13px;line-height:1;letter-spacing:.06em;text-transform:uppercase;border:1.5px solid currentColor;border-radius:99px;padding:7px 12px}
.stage h4{font-weight:800;font-size:clamp(22px,2.3vw,30px);line-height:1.1;letter-spacing:-.025em;text-wrap:balance;margin:14px 0 0}
.tbd{border:2.5px dashed currentColor;border-radius:10px;padding:.06em .22em;font-size:.8em;letter-spacing:0}
.c5 .aside{font-size:15px;line-height:1.45;background:var(--mist);border-radius:10px;padding:14px 18px;max-width:31em;margin-top:22px}
.c5 .but{font-weight:700}
.plus{font-weight:800;font-size:44px!important;line-height:1!important;margin-top:clamp(28px,3.5vw,40px)!important}
.c5 hr{border:0;border-top:1.5px solid var(--ink);margin:clamp(36px,4.5vw,52px) 0 0}
.more{padding:clamp(56px,7vw,96px) 0 clamp(64px,8vw,110px);text-align:center}
.more summary{display:inline-block;cursor:pointer;font-weight:600;font-size:16px;line-height:1;padding:13px 16px;border:1.5px solid var(--ink);border-radius:9px;list-style:none}
.more summary::-webkit-details-marker{display:none}
.more details[open] summary{background:var(--ink);color:var(--paper)}
.more details p{font-size:clamp(17px,1.3vw,19px);line-height:1.6;margin:1em auto 0;max-width:40em;text-align:left}
@media(max-width:600px){.card .big{font-size:clamp(34px,10.5vw,48px)}}
"""
# ---- figures of the poster
def badge(x, y, ok, r=13):
    d = 'M-6 0L-2 5L6 -5' if ok else 'M-5 -5L5 5M5 -5L-5 5'
    return (f'<g transform="translate({x} {y})"><circle r="{r}" fill="{GREEN if ok else RED}"/>'
            f'<path d="{d}" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>')

def ptile(x, y, w=64, h=46):
    """The prediction: a dashed violet tile of tokens."""
    n = 14; gx = (w - 3 * n) / 4; gy = (h - 2 * n) / 3
    sq = ''.join(f'<rect x="{x + gx + (n + gx) * i:.1f}" y="{y + gy + (n + gy) * j:.1f}" width="{n}" height="{n}" rx="3" fill="{VIOLET}" opacity="{op}"/>'
                 for (i, j), op in zip([(i, j) for j in range(2) for i in range(3)], [.45, 1, .7, .85, .5, 1]))
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#fff" stroke="{VIOLET}" stroke-width="2.5" stroke-dasharray="6 4"/>{sq}'

def ruler(x1, y1, x2, y2, col, w=3, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"{d}/>'
            f'<circle cx="{x1}" cy="{y1}" r="4" fill="{col}"/><circle cx="{x2}" cy="{y2}" r="4" fill="{col}"/>')

SCEN = {   # the three context frames, the possible future, the impossible future
 'reappear': (['far', 'near', 'hidden'], 'out', 'hidden',
              'Reappear scenario. Context clip: a ball rolls behind a screen and is hidden when the clip ends. Possible future: the ball rolls out. '
              'Impossible future: the ball never comes out.'),
 'empty': (['hidden', 'hidden', 'hidden'], 'hidden', 'out',
           'Empty scenario. Context clip: a screen and no ball. Possible future: still no ball. Impossible future: a ball rolls out from behind the screen.')}
def picks():
    """Step 1, one drawing per scenario. Above: the prediction is closer to the future without the object. Below, as its consequence: the accuracy of the four models in that scenario.
       The markup is the finished picture. The script PK_JS replays how it gets there: the prediction starts halfway between the two futures and ends at the nearer one,
       the verdict appears, and then the bars grow."""
    out = []; w = 96; h = w * 76 / 120; yp, yi = 30, 118; mid = (yp + yi + h) / 2; ox = 2
    W = 236; ax = W / 2; H = 84; y0 = 370; PW = W - 34; gw = PW / 4; bw = 30; yc = y0 - H / 2
    models = [('V-JEPA', '2-h'), ('V-JEPA', '2.1-g'), ('DINO-', 'Foresight'), ('Cosmos-', '4B')]
    for kind, name, col, ok, vals, title, why in [
            ('reappear', 'Reappear', ORANGE, False, [12.8, 16.7, 25.2, 19.6], 'Low Reappear accuracy',
             'The prediction is closer to the impossible future, in which the ball never comes out, so the model is wrong'),
            ('empty', 'Empty', SLATE, True, [93.7, 97.2, 83.2, 85.5], 'High Empty accuracy',
             'The prediction is closer to the possible future, in which there is still no ball, so the model is right')]:
        _, pos, imp, _ = SCEN[kind]; near_pos = ok          # the future without the object is the possible one only in Empty
        fx = ox + 98; cy = (yp if near_pos else yi) + h / 2; far = (yi if near_pos else yp) + h / 2; sgn = 8 if near_pos else -8
        x1, x2 = ox + 58, fx - 7
        fut = lambda y, st, c, t: frame(fx, y, st, w, c, 4) + f'<text x="{fx + w / 2}" y="{y + h + 16:.1f}" class="l" style="fill:{c}">{t}</text>'
        P, I = fut(yp, pos, GREEN, 'Possible'), fut(yi, imp, RED, 'Impossible')
        dot = lambda cls, x, y, op='': f'<circle class="{cls}" cx="{x}" cy="{y:.1f}" r="4" fill="{INK}"{op}/>'
        o = [f'<rect x="{ox}" y="3" width="12" height="12" rx="3" fill="{col}" stroke="{INK}" stroke-width="2"/><text x="{ox + 19}" y="14" class="t st">{name}</text>']
        # the consequence: an arrow down from the verdict, then the accuracy of the four models in this scenario
        so = [f'<path d="M{ax} 210V230M{ax - 6} 224L{ax} 231L{ax + 6} 224" fill="none" stroke="{INK}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>',
              f'<text x="{ax}" y="253" class="t">{title}</text>',
              f'<line x1="0" x2="{PW}" y1="{yc}" y2="{yc}" stroke="{INK}" stroke-width="1.2" opacity=".4"/>',
              f'<text x="{PW + 4}" y="{yc - 1}" class="x st">chance</text><text x="{PW + 4}" y="{yc + 10}" class="x st">50%</text>',
              f'<path d="M0 {y0}H{PW}" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>']
        br = []
        for i, ((m1, m2), v) in enumerate(zip(models, vals)):
            cx = gw * (i + .5); bh = v / 100 * H
            so.append(f'<text x="{cx:.1f}" y="{y0 + 14}" class="x">{m1}</text><text x="{cx:.1f}" y="{y0 + 25}" class="x">{m2}</text>')
            br.append(f'<rect class="pk-br" data-h="{bh:.1f}" data-y0="{y0}" x="{cx - bw / 2:.1f}" y="{y0 - bh:.1f}" width="{bw}" height="{bh:.1f}" rx="3" fill="{col}" stroke="{INK}" stroke-width="2"/>'
                      f'<text class="v pk-bv" x="{cx:.1f}" y="{y0 - bh - 6:.1f}">{v}</text>')
        o.append(f'<g class="pk" data-dy="{mid - cy:.1f}" data-s="{sgn}" data-cy="{cy:.1f}" data-b="{fx + w + 21} {cy:.1f}">'
                 + (P if near_pos else I) + f'<g class="pk-far" opacity=".4">{I if near_pos else P}</g>'
                 + f'<line class="pk-fl" x1="{x1}" y1="{cy + sgn:.1f}" x2="{x2}" y2="{far:.1f}" stroke="{INK}" stroke-width="1.8" stroke-linecap="round" stroke-dasharray="2 5" opacity=".55"/>'
                 + dot('pk-fc', x1, cy + sgn, ' opacity=".55"') + dot('pk-fe', x2, far, ' opacity=".55"')
                 + f'<line class="pk-nl" x1="{x1}" y1="{cy:.1f}" x2="{x2}" y2="{cy:.1f}" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
                 + dot('pk-nc', x1, cy) + dot('pk-ne', x2, cy)
                 + f'<g class="pk-t">{ptile(ox, cy - 21, 54, 42)}<text x="{ox + 27}" y="{cy + 40:.1f}" class="l">Prediction</text></g>'
                 + f'<g class="pk-b">{badge(fx + w + 21, cy, ok)}</g>'
                 + f'<g class="pk-so">{"".join(so)}</g>{"".join(br)}</g>')
        nums = ', '.join(f'{m1.rstrip("-")}{"-" if m1.endswith("-") else " "}{m2} {v}' for (m1, m2), v in zip(models, vals))
        out.append(f'<svg class="pks" viewBox="0 0 {W} {y0 + 32}" role="img" aria-label="{name}. {why}. {title}, in percent: {nums}. Chance is 50.">{"".join(o)}</svg>')
    return '<div class="pkg">' + ''.join(out) + '</div>'

PK_JS = r"""<script>
/* Step 1 as a loop. In each scenario the prediction appears halfway between the two futures, with a distance to each.
   Then it settles next to the nearer one, the other fades, and the verdict appears. An arrow leads down to the accuracy
   of the four models in that scenario, and the bars grow. Reappear first, then Empty. The finished picture then holds for about four seconds.
   With reduced motion, or without this script, the finished picture is shown. */
(()=>{const fig=document.getElementById('pk');if(!fig)return;
const btn=fig.querySelector('.ov-ctl'),RM=matchMedia('(prefers-reduced-motion: reduce)').matches,T=13,END=9;
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),ease=u=>{u=cl(u);return u*u*(3-2*u)},back=u=>{u=cl(u);return 1+2.4*(u-1)**3+1.4*(u-1)**2};
const set=(e,o)=>{for(const k in o)e.setAttribute(k,typeof o[k]==='number'?o[k].toFixed(2):o[k])};
const ps=[...fig.querySelectorAll('.pk')].map((g,i)=>{const q=c=>g.querySelector('.pk-'+c),d=g.dataset;
  return {t0:.4+3.9*i,so:q('so'),br:[...g.querySelectorAll('.pk-br')].map(e=>({e,h:+e.dataset.h,y0:+e.dataset.y0})),bv:[...g.querySelectorAll('.pk-bv')],dy:+d.dy,s:+d.s,cy:+d.cy,bc:d.b.split(' ').map(Number),t:q('t'),far:q('far'),nl:q('nl'),nc:q('nc'),ne:q('ne'),fl:q('fl'),fc:q('fc'),fe:q('fe'),b:q('b')}});
function draw(t){const out=1-cl((t-12.1)/.5);
  for(const p of ps){const a=cl((t-p.t0)/.4)*out,u=ease((t-p.t0-1.1)/1),y=p.cy+p.dy*(1-u),fy=y+p.s*u,fo=a*(1-.45*u),k=.5+.5*back((t-p.t0-2.15)/.35);
    set(p.t,{transform:`translate(0 ${(p.dy*(1-u)).toFixed(1)})`,opacity:a});
    set(p.nl,{y1:y,'stroke-width':2.2+2.3*u,opacity:a});set(p.nc,{cy:y,opacity:a});set(p.ne,{opacity:a});
    set(p.fl,{y1:fy,'stroke-width':2.2-.4*u,'stroke-dasharray':u>.55?'2 5':'none',opacity:fo});set(p.fc,{cy:fy,opacity:fo});set(p.fe,{opacity:fo});
    set(p.far,{opacity:1-.6*u*out});
    set(p.b,{opacity:cl((t-p.t0-2.15)/.2)*out,transform:`translate(${p.bc[0]} ${p.bc[1]}) scale(${k.toFixed(3)}) translate(${-p.bc[0]} ${-p.bc[1]})`});
    set(p.so,{opacity:cl((t-p.t0-2.6)/.35)*out});
    p.br.forEach((r,i)=>{const g=ease((t-p.t0-3-i*.09)/.5),h=Math.max(.01,r.h*g);set(r.e,{y:r.y0-h,height:h,opacity:cl(g*8)*out})});
    p.bv.forEach((e,i)=>set(e,{opacity:cl((t-p.t0-3.45-i*.09)/.2)*out}))}}
let t=RM?END:0,on=!RM,seen=false,run=false,last=0;
function tick(now){if(!on||!seen){run=false;return}t=(t+Math.min(.05,(now-last)/1000))%T;last=now;draw(t);requestAnimationFrame(tick)}
function go(){btn.textContent=on?'Pause':'Play';if(on&&seen&&!run){run=true;last=performance.now();requestAnimationFrame(tick)}}
btn.addEventListener('click',()=>{on=!on;go()});
new IntersectionObserver(([e])=>{seen=e.isIntersecting;go()},{threshold:.3}).observe(fig);
draw(t);go()})();
</script>"""

def dt(*items, more=''):
    """Details that are not needed to follow the story: closed by default, behind a button.
       more: a block that comes before the list, for a result that needs a picture of its own."""
    return (f'<details class="dt"><summary><span class="dt-o">Show details</span><span class="dt-c">Hide details</span></summary>{more}<ul>'
            + ''.join(f'<li>{x}</li>' for x in items) + '</ul></details>')

def retrieved(tall=False):
    """Step 1, inside the details. The paper's candidate-retrieval figure, redrawn: a prediction, and how often each candidate future is the closest to it.
       tall: for a phone. The context clip and the prediction sit above the chart instead of beside it, so the chart has the whole width."""
    o = []; H = 120; fw = 104; fh = fw * 76 / 120; A = f'fill="none" stroke="{INK}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"'
    if tall:
        W = 372; x0 = 0; dy = 108; cx0 = W / 2 - 110
        o.append(frame(cx0, 0, 'hidden', fw) + f'<text x="{cx0 + fw / 2}" y="{fh + 16:.1f}" class="l">Context clip</text>')
        o.append(f'<path d="M{cx0 + fw + 10} {fh / 2:.1f}H{cx0 + fw + 34}M{cx0 + fw + 27} {fh / 2 - 6:.1f}L{cx0 + fw + 35} {fh / 2:.1f}L{cx0 + fw + 27} {fh / 2 + 6:.1f}" {A}/>')
        o.append(ptile(cx0 + fw + 48, fh / 2 - 23, 64, 46) + f'<text x="{cx0 + fw + 80}" y="{fh + 16:.1f}" class="l">Prediction</text>')
    else:
        W = 520; x0 = 150; dy = 0
        # left: the context clip and the prediction made from it
        o.append(frame(4, 34, 'hidden', fw) + f'<text x="{4 + fw / 2}" y="{34 + fh + 16:.1f}" class="l">Context clip</text>')
        o.append(f'<path d="M56 {34 + fh + 26:.1f}V{34 + fh + 44:.1f}M50 {34 + fh + 38:.1f}L56 {34 + fh + 45:.1f}L62 {34 + fh + 38:.1f}" {A}/>')
        ty = 34 + fh + 54
        o.append(ptile(24, ty, 64, 46) + f'<text x="56" y="{ty + 64:.1f}" class="l">Prediction</text>')
    y0 = 156 + dy; gw = (W - x0) / 3
    o.append(f'<text x="{x0}" y="{dy + 14}" class="s">Selected as the closest future</text>')
    for i, (v, col, fill, fr, lab) in enumerate([(88.0, RED, RED, 'ghost', 'Disappearance'), (5.9, INK, '#fff', 'fly', 'Other motions'), (6.1, GREEN, GREEN, 'out', 'True continuation')]):
        cx = x0 + gw * (i + .5); bh = max(2.5, v / 100 * H)
        o.append(f'<rect x="{cx - 32:.1f}" y="{y0 - bh:.1f}" width="64" height="{bh:.1f}" rx="3" fill="{fill}" stroke="{INK}" stroke-width="2.5"/>'
                 f'<text x="{cx:.1f}" y="{y0 - bh - 8:.1f}" class="v">{v}%</text>')
        o.append(frame(cx - fw / 2, y0 + 16, fr, fw, col, 4) + f'<text x="{cx:.1f}" y="{y0 + 16 + fh + 18:.1f}" class="l" style="fill:{col}">{lab}</text>')
    o.append(f'<path d="M{x0} {y0}H{W}" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>')
    return (f'<svg class="{"tallonly" if tall else "wideonly"}" viewBox="0 0 {W} {y0 + 16 + fh + 28:.0f}" role="img" aria-label="Which candidate future is closest to the prediction, averaged over four models. '
            f'Disappearance: 88.0 percent. Other motions: 5.9 percent. The true continuation: 6.1 percent.">{"".join(o)}</svg>')

# The page's own mark (the same drawing as favicon.svg): half of the circle is there, half is only outlined.
MARK = ('<svg class="mark" viewBox="1 1 30 30" aria-hidden="true"><path d="M16 3a13 13 0 0 0 0 26z" fill="#F4683A"/>'
        '<path d="M16 3a13 13 0 0 0 0 26" fill="none" stroke="#15223B" stroke-width="3"/>'
        '<path d="M16 3a13 13 0 0 1 0 26" fill="none" stroke="#15223B" stroke-width="3" stroke-dasharray="7.4 4.71" stroke-dashoffset="-4.71"/></svg>')

def vid(name, lab, k=None):
    """A real clip from videos/. It does not load until it is about to play: the poster stands in."""
    return (f'<video{" data-k=" + k if k else ""} muted playsinline preload="none" poster="videos/{name}.jpg" aria-label="{lab}">'
            f'<source src="videos/{name}.mp4" type="video/mp4"></video>')

PAUSE = '<button class="vc ov-ctl" type="button">Pause</button>'      # in the corner of a figure box
PAUSE_IN = '<button class="vc vb" type="button">Pause</button>'       # in the flow of the text

def scen_vid(base, labs):
    """ToBeBench, one scenario, with a real sample: the context clip, the prediction, and the distance from the prediction to each of the two futures.
       The context plays first, then the two futures together (the script CLIP_JS)."""
    line = lambda a, b, col: (f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{col}" stroke-width="3" stroke-linecap="round" vector-effect="non-scaling-stroke"/>')
    wide = f'<svg class="wideonly" viewBox="0 0 100 100" preserveAspectRatio="none">{line((5, 50), (95, 23.6), GREEN)}{line((5, 50), (95, 76.4), RED)}</svg>'
    tall = f'<svg class="tallonly" viewBox="0 0 100 100" preserveAspectRatio="none">{line((50, 8), (26, 92), GREEN)}{line((50, 8), (74, 92), RED)}</svg>'
    tiles = ''.join(f'<i style="opacity:{a}"></i>' for a in [.45, 1, .7, .85, .5, .95])
    return ('<div class="sv clips">'
            f'<figure class="sv-c">{vid(base + "_ctx", labs[0], "ctx")}<figcaption class="chip">Context clip</figcaption></figure>'
            '<span class="sv-a" aria-hidden="true"></span>'
            f'<div class="sv-p" aria-hidden="true"><span class="pr">{tiles}</span><span class="cap">Prediction</span></div>'
            f'<div class="sv-l" aria-hidden="true">{wide}{tall}<span class="g">distance</span><span class="r">distance</span></div>'
            f'<div class="sv-f fut"><figure class="pos">{vid(base + "_pos", labs[1], "pos")}<figcaption class="chip">Possible future</figcaption></figure>'
            f'<figure class="imp">{vid(base + "_imp", labs[2], "imp")}<figcaption class="chip">Impossible future</figcaption></figure></div>'
            '<p class="sv-r"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="12" fill="#1F8A4C"/><path d="M6.5 12.5L10.5 16.5L17.5 8" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
            '<span>Right when the prediction is closer to the <b>possible future</b>.</span></p></div>')

def decoded(cls, head, items, why, split=2):
    """Clips of the same sample side by side, started together: context frames first, then what really happened or what a predictor predicted, decoded to pixels.
       The chip on each clip says which of the two is on screen. A predicted future gets the dashed violet edge that predictions have everywhere on the page.
       The line under the clips says why they are noisy: the predictors output tokens, and the pixels are our own decoding of them."""
    fig = lambda name, lab, cap, pred: (f'<figure{" class=pd" if pred else ""}>{vid(name, lab)}<span class="chip" aria-hidden="true"><i>Context</i><b>{"Predicted" if pred else "Future"}</b></span>'
                                        f'<figcaption>{cap}</figcaption></figure>')
    return (f'<div class="fig reel dec clips" data-vg data-split="{split}"><p class="fh">{head}</p><div class="dg {cls}">'
            + ''.join(fig(*it) for it in items) + f'</div><p class="fn">{why}</p>{PAUSE}</div>')

def pair():
    """Step 5, stage 2: one training pair of ToBeSyn-Pair. One context clip, a possible future and an impossible one."""
    return ('<div class="fig reel tri clips" data-seq><p class="fh">One training pair from ToBeSyn-Pair</p><div class="dg three sq">'
            f'<figure>{vid("pair_ctx", "Context clip: a small purple cylinder slides behind a large blue one.", "ctx")}<figcaption class="chip">Context</figcaption></figure>'
            f'<figure class="pos fut">{vid("pair_pos", "Possible future: the purple cylinder comes out on the other side.", "pos")}<figcaption class="chip">Possible</figcaption></figure>'
            f'<figure class="imp fut">{vid("pair_imp", "Impossible future: the purple cylinder never comes out.", "imp")}<figcaption class="chip">Impossible</figcaption></figure>'
            f'</div>{PAUSE}</div>')

def bench():
    """ToBeBench as its own section: what the data is, before any result. One row per scenario, each with a real sample, then one clip of each of its four parts."""
    row = lambda n, base, name, sw, text, labs: (
        f'<article class="sc" data-seq><div class="txt"><span class="sn">Scenario {n}</span><h3><i class="sw {sw}"></i>{name}</h3>{text}{PAUSE_IN}</div>'
        f'{scen_vid(base, labs)}</article>')
    part = lambda f, name, what, lab: f'<figure>{vid("part_" + f, lab)}<figcaption><b>{name}</b>{what}</figcaption></figure>'
    return ('<section class="bench" aria-labelledby="bench"><h2 class="sec" id="bench">' + MARK + 'ToBeBench</h2>'
            '<p class="lede">Our diagnostic benchmark. Two scenarios, scored separately.</p><div class="scn">'
            + row(1, 'tobereal_ball', 'Reappear', 'ball',
                  '<p>An object is hidden when the context clip ends.</p>'
                  '<p><b class="g">Possible:</b> it comes back. <b class="r">Impossible:</b> it never does.</p>',
                  ['Context clip: a ball rolls behind a basket and is hidden when the clip ends.',
                   'Possible future: the ball rolls out on the other side of the basket.', 'Impossible future: the ball never comes out.'])
            + row(2, 'tobereal_ball_empty', 'Empty', 'empty',
                  '<p>The context clip has no object.</p>'
                  '<p><b class="g">Possible:</b> the scene stays empty. <b class="r">Impossible:</b> an object appears.</p>',
                  ['Context clip: the same basket, with no ball.', 'Possible future: the scene stays empty.',
                   'Impossible future: a ball rolls out from behind the basket.'])
            + '</div>'
            f'<div class="parts clips" data-vg><p class="ph"><span><b>Four parts.</b> Each has both scenarios.</span>{PAUSE_IN}</p><div class="pg">'
            + part('synp', 'ToBeSyn-P', 'Primitive shapes', 'A ToBeSyn-P sample: a blue cube slides down a slope, a board rises and hides it, and it slides on.')
            + part('synr', 'ToBeSyn-R', 'Realistic objects', 'A ToBeSyn-R sample: a scooter drives across a lawn, a board rises and hides it, and it drives on.')
            + part('real', 'ToBeReal', 'Natural videos', 'A ToBeReal sample: an apple is rolled behind a box on a table and comes out on the other side.')
            + part('robot', 'ToBeRobot', 'Simulated robot manipulation', 'A ToBeRobot sample: a robot arm holds a box over a conveyor belt, and an object on the belt passes behind it.')
            + '</div></div>'
            + dt('Every sample is one context clip with two futures, one possible and one impossible. The two share the same context.',
                 'The model is right when its prediction is closer to the possible future. Chance is 50%.',
                 'In Reappear, the object is visible earlier in the context and fully hidden in its final frame.',
                 'The two rows show ToBeReal samples of one scene, slowed down and mirrored. Each of the four clips is one sample: its context, then its possible future.')
            + '</section>')

def overview(tall=False):
    """Between steps 1 and 2, as a short loop: a clip plays, its frames go into the encoder and come out as context tokens,
       the predictor takes those and puts out the tokens of the future. The script OV_JS moves the parts; this only places them.
       Each moving part carries where it starts (data-a) and where it ends (data-b), so one script drives both layouts."""
    lab = ('V-JEPA 2 has two parts. The encoder turns the input video into context tokens. The predictor takes the context tokens and predicts '
           'the tokens of the future. The prediction is made in latent space, as tokens and not as pixels.')
    def clip(x, y, w):      # the input video: the same scene as everywhere else, with a ball that the script rolls behind the screen
        k = w / 120
        return (f'<g transform="translate({x} {y}) scale({k:.4f})"><rect width="120" height="76" rx="8" fill="#fff"/>'
                f'<path d="M1 56H119V68a7 7 0 0 1-7 7H8a7 7 0 0 1-7-7Z" fill="{TINT}"/><path d="M1 56H119" stroke="{INK}" stroke-width="2"/>'
                f'<circle class="ov-ball" cx="15" cy="46.5" r="8" fill="{ORANGE}" stroke="{INK}" stroke-width="2"/>'
                f'<rect x="50" y="20" width="22" height="42" rx="2.5" fill="{INK}"/>'
                f'<rect x="1" y="1" width="118" height="74" rx="7" fill="none" stroke="{INK}" stroke-width="{2.5 / k:.2f}"/></g>'
                f'<rect x="{x}" y="{y + w * 76 / 120 + 9:.1f}" width="{w}" height="5" rx="2.5" fill="{INK}" opacity=".14"/>'
                f'<rect class="ov-bar" data-w="{w}" x="{x}" y="{y + w * 76 / 120 + 9:.1f}" width="0" height="5" rx="2.5" fill="{INK}"/>')
    def box(cls, x, y, w, h, col, t):
        return (f'<g class="{cls}" data-c="{x + w / 2} {y + h / 2}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{col}" stroke="{INK}" stroke-width="2.5"/>'
                f'<text x="{x + w / 2}" y="{y + h / 2 + (7 if not tall else 6)}" class="m">{t}</text></g>')
    def toks(cls, xs, y, w, h, col, tint, pred):
        d = ' stroke-dasharray="7 5"' if pred else ''
        slot = ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="none" stroke="{col}" stroke-width="2" opacity=".28"{d}/>' for x in xs)
        return slot + ''.join(f'<rect class="{cls}" data-c="{x + w / 2} {y + h / 2}" x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{tint}" '
                              f'stroke="{col}" stroke-width="3"{d}/>' for x in xs)
    dots = lambda cls, n, a, b, col: ''.join(f'<circle class="{cls}" data-a="{a[0]} {a[1]}" data-b="{b[0]} {b[1]}" r="5.5" fill="{col}" opacity="0"/>' for _ in range(n))
    chips = lambda a, b: ''.join(f'<g class="ov-chip" data-a="{a[0]} {a[1]}" data-b="{b[0]} {b[1]}" opacity="0">{frame(0, 0, st, 46)}</g>'
                                 for st in ['far', 'near', 'half', 'hidden'])
    if tall:
        tx = [38 + 68 * i for i in range(4)]
        o = clip(55, 8, 230) + '<text x="170" y="188" class="l">Input video (context clip)</text>' + arrow(170, 198, 170, 216)
        o += chips((147, 150), (147, 240)) + box('ov-enc', 80, 226, 180, 56, BLUE, 'Encoder') + arrow(170, 290, 170, 308)
        o += dots('ov-d1', 4, (170, 286), (170, 314), BLUE) + toks('ov-tok', tx, 318, 60, 26, BLUE, '#DCE8FF', False)
        o += '<text x="170" y="368" class="l">Context tokens (what it saw)</text>' + arrow(170, 378, 170, 396)
        o += dots('ov-d2', 3, (170, 374), (170, 402), BLUE) + box('ov-pred', 80, 406, 180, 56, VIOLET, 'Predictor') + arrow(170, 470, 170, 488)
        o += dots('ov-d3', 4, (170, 466), (170, 494), VIOLET) + toks('ov-fut', tx, 498, 60, 26, VIOLET, '#EAE3FD', True)
        o += ('<text x="170" y="548" class="l">Future tokens (what it predicts)</text>'
              '<text x="170" y="568" class="s" text-anchor="middle">Predicted in latent space: tokens, not pixels.</text>')
        return f'<svg class="tallonly ov" viewBox="0 0 340 576" role="img" aria-label="{lab}">{o}</svg>'
    c = [520 + 34 * i for i in range(4)]; f = [888 + 34 * i for i in range(4)]
    o = clip(0, 81, 250) + arrow(268, 160, 320, 160) + chips((228, 145.5), (350, 145.5)) + box('ov-enc', 330, 114, 140, 92, BLUE, 'Encoder')
    o += arrow(482, 160, 510, 160) + dots('ov-d1', 4, (476, 160), (518, 160), BLUE) + toks('ov-tok', c, 118, 26, 84, BLUE, '#DCE8FF', False)
    o += arrow(660, 160, 688, 160) + dots('ov-d2', 3, (654, 160), (696, 160), BLUE) + box('ov-pred', 698, 114, 140, 92, VIOLET, 'Predictor')
    o += arrow(850, 160, 878, 160) + dots('ov-d3', 4, (844, 160), (886, 160), VIOLET) + toks('ov-fut', f, 118, 26, 84, VIOLET, '#EAE3FD', True)
    o += ('<text x="125" y="284" class="l">Input video</text><text x="125" y="305" class="s" text-anchor="middle">(context clip)</text>'
          '<text x="583" y="284" class="l">Context tokens</text><text x="583" y="305" class="s" text-anchor="middle">(what it saw)</text>'
          '<text x="951" y="284" class="l">Future tokens</text><text x="951" y="305" class="s" text-anchor="middle">(what it predicts)</text>'
          f'<path d="M0 58V50H250V58" fill="none" stroke="{INK}" stroke-width="1.5" opacity=".5"/><text x="125" y="38" class="s" text-anchor="middle">pixels</text>'
          f'<path d="M520 58V50H1016V58" fill="none" stroke="{INK}" stroke-width="1.5" opacity=".5"/>'
          '<text x="768" y="38" class="s" text-anchor="middle">latent space: tokens, not pixels</text>')
    return f'<svg class="wideonly ov" viewBox="-4 14 1026 300" role="img" aria-label="{lab}">{o}</svg>'

OV_JS = r"""<script>
/* The V-JEPA 2 loop. One clock, about nine seconds: the clip plays and its frames go into the encoder, context tokens come out,
   they go into the predictor, future tokens come out, everything holds, then it starts again.
   With reduced motion it shows the finished picture and does not move. */
(()=>{const fig=document.getElementById('ov');if(!fig)return;
const btn=fig.querySelector('.ov-ctl'),RM=matchMedia('(prefers-reduced-motion: reduce)').matches,T=9.4,END=7.6;
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),ease=u=>{u=cl(u);return u*u*(3-2*u)},back=u=>{u=cl(u);return 1+2.4*(u-1)**3+1.4*(u-1)**2};
const bell=u=>u<=0||u>=1?0:Math.min(1,u*5,(1-u)*5),bump=(x,d)=>x>0&&x<d?Math.sin(Math.PI*x/d):0,pt=s=>s.split(' ').map(Number);
const sets=[...fig.querySelectorAll('svg.ov')].map(svg=>{const q=s=>[...svg.querySelectorAll(s)],ab=e=>[pt(e.dataset.a),pt(e.dataset.b)],c=e=>pt(e.dataset.c);
  return {svg,ball:q('.ov-ball')[0],bar:q('.ov-bar')[0],chips:q('.ov-chip').map(e=>[e,...ab(e)]),enc:q('.ov-enc').map(e=>[e,c(e)])[0],pred:q('.ov-pred').map(e=>[e,c(e)])[0],
    tok:q('.ov-tok').map(e=>[e,c(e)]),fut:q('.ov-fut').map(e=>[e,c(e)]),d1:q('.ov-d1').map(e=>[e,...ab(e)]),d2:q('.ov-d2').map(e=>[e,...ab(e)]),d3:q('.ov-d3').map(e=>[e,...ab(e)])}});
const at=(e,c,k)=>e.setAttribute('transform',`translate(${c[0]} ${c[1]}) scale(${k.toFixed(3)}) translate(${-c[0]} ${-c[1]})`);
const fly=([e,a,b],u,k=1)=>{const v=ease(u);e.setAttribute(e.tagName==='g'?'transform':'cx',e.tagName==='g'?`translate(${(a[0]+(b[0]-a[0])*v).toFixed(1)} ${(a[1]+(b[1]-a[1])*v).toFixed(1)})`:(a[0]+(b[0]-a[0])*v).toFixed(1));
  if(e.tagName!=='g')e.setAttribute('cy',(a[1]+(b[1]-a[1])*v).toFixed(1));e.setAttribute('opacity',(bell(u)*k).toFixed(2))};
const pop=([e,c],u,out)=>{e.setAttribute('opacity',(cl(u*1.6)*out).toFixed(2));at(e,c,.6+.4*back(u))};
function draw(t){const out=1-cl((t-8.5)/.5),C0=i=>.45+.72*i;
  for(const s of sets){if(!s.svg.getClientRects().length)continue;                 // only the layout that is on screen
    s.ball.setAttribute('cx',(15+46*ease(t/2.9)).toFixed(1));s.ball.setAttribute('opacity',(cl(t/.3)*out).toFixed(2));
    s.bar.setAttribute('width',(s.bar.dataset.w*cl(t/2.9)).toFixed(1));s.bar.setAttribute('opacity',out.toFixed(2));
    let e=0;s.chips.forEach((c,i)=>{fly(c,(t-C0(i))/.72);e+=bump(t-C0(i)-.55,.4)});at(s.enc[0],s.enc[1],1+.045*e);
    s.d1.forEach((d,i)=>fly(d,(t-C0(i)-.72)/.34));s.tok.forEach((k,i)=>pop(k,(t-C0(i)-1)/.34,out));
    s.d2.forEach((d,i)=>fly(d,(t-4.05-.2*i)/.42));
    let p=bump(t-4.4,.5);s.d3.forEach((d,i)=>{fly(d,(t-4.8-.42*i)/.34);p+=.6*bump(t-4.75-.42*i,.3)});at(s.pred[0],s.pred[1],1+.045*p);
    s.fut.forEach((k,i)=>pop(k,(t-5.1-.42*i)/.34,out))}}
let t=RM?END:0,on=!RM,seen=false,run=false,last=0;
function tick(now){if(!on||!seen){run=false;return}t=(t+Math.min(.05,(now-last)/1000))%T;last=now;draw(t);requestAnimationFrame(tick)}
function go(){btn.textContent=on?'Pause':'Play';if(on&&seen&&!run){run=true;last=performance.now();requestAnimationFrame(tick)}}
btn.addEventListener('click',()=>{on=!on;go()});
addEventListener('resize',()=>draw(t));
new IntersectionObserver(([e])=>{seen=e.isIntersecting;go()},{threshold:.2}).observe(fig);
draw(t);go()})();
</script>"""

FW = 58; FH = FW * 76 / 120   # the small frames of steps 3 and 4

def levels(roll=False):
    """Steps 3 and 4, on three levels that share their columns: the video, its tokens, and the predictor's attention to each context block.
       Step 3 (single pass): the object tokens are in the first two context blocks, but the attention peaks on the final block, and the future has no object.
       Step 4 (rollout): the future is predicted one block at a time, the attention is even across the context, and the object is back.
       The attention bars are a drawing of the shape. The values the paper gives (Section 4.4) are in the details under each figure.
       Both play as a loop: every part that comes in carries when (data-t) and how (data-k), and the script LV_JS moves it. The markup is the finished picture."""
    cx = [0, 63, 126]; fx = [228, 291, 354]; fy = 22; ty = 86; base = 176
    tc = [.3, .9, 1.5]                                    # when each context block comes in
    if roll: tf, ta, tb = [3.4, 4.7, 6.0], 2.4, [2.7] * 3     # future blocks one after the other; the attention is there before the first
    else:    tf, ta, tb = [2.5] * 3, 3.1, [3.5, 3.5, 3.8]     # future blocks all at once; then the attention, the final block last
    A = lambda k, t, c=None, d=None: (f' class="lv" data-k="{k}" data-t="{t:.2f}"' + (f' data-c="{c[0]:.1f} {c[1]:.1f}"' if c else '') + (f' data-d="{d}"' if d else ''))
    G = lambda k, t, inner, c=None: f'<g{A(k, t, c)}>{inner}</g>'
    fmid = lambda x: (x + FW / 2, fy + FH / 2); tmid = lambda x: (x + FW / 2, ty + 16.5)
    def toks(x, obj=None, pred=False):      # one block of tokens: three by two, under its frame
        col, tint, d = (VIOLET, '#EAE3FD', ' stroke-dasharray="4 3"') if pred else (BLUE, '#DCE8FF', '')
        return ''.join(f'<rect x="{x + 3 + 19 * c}" y="{ty + 19 * r}" width="14" height="14" rx="3" '
                       + (f'fill="{ORANGE}" stroke="{INK}" stroke-width="1.8"{d}/>' if (c, r) == obj else f'fill="{tint}" stroke="{col}" stroke-width="1.8"{d}/>')
                       for r in range(2) for c in range(3))
    line = lambda w: f'fill="none" stroke="{VIOLET}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    o = [] if roll else [f'<rect{A("fade", 4.2)} x="{cx[2] - 5}" y="{fy - 6}" width="{FW + 10}" height="{base + 18 - fy + 6}" rx="9" fill="{VIOLET}" fill-opacity=".13"/>']   # the final block, down all three levels
    o.append('<text x="92" y="9" class="l">Context blocks</text><text x="320" y="9" class="l">Future blocks</text>')
    for i, (x, st, ob) in enumerate(zip(cx, ['far', 'near', 'hidden'], [(0, 1), (1, 1), None])):      # the context: frame, what it is, its tokens
        o.append(G('pop', tc[i], frame(x, fy, st, FW), fmid(x))
                 + G('fade', tc[i], f'<text x="{x + FW / 2}" y="{fy + FH + 14:.1f}" class="s{" hid" if i == 2 else ""}" text-anchor="middle">{"hidden" if i == 2 else "visible"}</text>')
                 + G('pop', tc[i] + .25, toks(x, ob), tmid(x)))
    for i, (x, st, ob) in enumerate(zip(fx, ['peek', 'out', 'out2'], [(1, 1), (2, 1), (2, 1)])):      # the future
        if roll:      # a frame with the object, numbered in the order it is predicted
            fr = (frame(x, fy, st, FW, VIOLET, 4.5) + f'<circle cx="{x + 3}" cy="{fy + 2}" r="9" fill="{VIOLET}"/>'
                  f'<text x="{x + 3}" y="{fy + 6.3}" class="l" style="fill:#fff;font-size:12px">{i + 1}</text>')
        else: fr = frame(x, fy, 'ghost', FW, VIOLET, 4.5, '9 6')
        o.append(G('pop', tf[i] + .25 if roll else 5.2, fr, fmid(x)) + G('pop', tf[i], toks(x, ob if roll else None, True), tmid(x)))
    o.append(G('fade', tf[0], f'<text x="320" y="{fy + FH + 14:.1f}" class="s" text-anchor="middle">{"rolled out one at a time" if roll else "all predicted in a single pass"}</text>'))
    # the predictor looks back at the context
    o.append(f'<path{A("draw", ta)} pathLength="1" d="M221 {ty + 16.5}H195" {line(3)}/><path{A("fade", ta + .25)} d="M203 {ty + 9.5}L194 {ty + 16.5}L203 {ty + 23.5}" {line(3)}/>')
    if roll:      # each predicted block is fed back in to predict the next: down, across, and straight up into the next block
        for i in range(2):
            a, b = fx[i] + FW / 2 + 7, fx[i + 1] + FW / 2 - 7
            o.append(f'<path{A("draw", tf[i] + .8, d=.45)} pathLength="1" d="M{a} {ty + 38}C{a} {ty + 58} {b} {ty + 58} {b} {ty + 47}V{ty + 38.5}" {line(2.5)}/>'
                     f'<path{A("fade", tf[i] + 1.15, d=.2)} d="M{b - 4.5} {ty + 43.5}L{b} {ty + 38}L{b + 4.5} {ty + 43.5}" {line(2.5)}/>')
    for i, (x, h) in enumerate(zip(cx, [20, 20, 20] if roll else [6, 8, 42])):      # attention to each context block: a drawing of its shape, with words and not values
        o.append(f'<rect{A("grow", tb[i], d=.7 if h > 30 else None)} x="{x + 14}" y="{base - h}" width="30" height="{h}" rx="2.5" fill="{VIOLET}" stroke="{INK}" stroke-width="1.8"/>'
                 + ('' if roll else G('fade', tb[i] + (.6 if i == 2 else .4), f'<text x="{x + FW / 2}" y="{base + 14}" class="s{" hid" if i == 2 else ""}" text-anchor="middle">{"peak" if i == 2 else "low"}</text>')))
    if roll: o.append(G('fade', tb[0] + .5, f'<text x="92" y="{base + 14}" class="s" text-anchor="middle">no peak on the final block</text>'))
    ly = base - 26
    o.append(f'<path d="M-2 {base}H186" stroke="{INK}" stroke-width="2" stroke-linecap="round"/>'
             f'<rect x="228" y="{ly}" width="11" height="11" rx="2.5" fill="{ORANGE}" stroke="{INK}" stroke-width="1.8"/>'
             f'<text x="246" y="{ly + 10}" class="s">object tokens</text>'
             f'<rect x="228" y="{ly + 22}" width="11" height="11" rx="2.5" fill="{VIOLET}" stroke="{INK}" stroke-width="1.8"/>'
             f'<text x="246" y="{ly + 32}" class="s">predictor attention</text>')
    lab = ('Three rows with the same columns. Top, the video: the ball is visible in the first two context blocks and hidden behind the screen in the final one. '
           + ('The three future blocks are rolled out one at a time, and the ball comes out from behind the screen. Middle, the tokens: the object tokens are in the first two '
              'context blocks and in the predicted future blocks, and each predicted block is fed back in to predict the next. Bottom, the predictor’s attention to the '
              'object’s location in each context block: even, with no peak on the final block.' if roll else
              'The three future blocks are all predicted in a single pass, and have no ball. Middle, the tokens: the object tokens are in the first two context blocks. '
              'Bottom, the predictor’s attention to the object’s location in each context block: low on the first two, with its peak on the final block.'))
    return f'<svg class="msvg asvg" viewBox="-6 -3 422 {base + 22}" role="img" aria-label="{lab}">{"".join(o)}</svg>'

LV_JS = r"""<script>
/* Steps 3 and 4 as loops, one clock per figure. The context blocks come in, then the future:
   in step 3 all three blocks at once and the attention peaks on the final block, in step 4 one block after the other, each fed back in.
   Each part says when it starts (data-t) and how it comes in (data-k): pop, fade, grow (a bar) or draw (a line).
   With reduced motion, or without this script, the finished picture is shown. */
(()=>{const RM=matchMedia('(prefers-reduced-motion: reduce)').matches,T=9.4,OUT=8.4,END=7.6,DUR={pop:.34,fade:.3,grow:.5,draw:.4};
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),ease=u=>{u=cl(u);return u*u*(3-2*u)},back=u=>{u=cl(u);return 1+2.4*(u-1)**3+1.4*(u-1)**2};
document.querySelectorAll('.fig.lvf').forEach(fig=>{const btn=fig.querySelector('.ov-ctl');
const ps=[...fig.querySelectorAll('.lv')].map(e=>{const d=e.dataset;return {e,k:d.k,t0:+d.t,d:+d.d||DUR[d.k],c:d.c?d.c.split(' ').map(Number):0,h:+e.getAttribute('height'),y:+e.getAttribute('y')}});
function draw(t){const out=1-cl((t-OUT)/.5);
  for(const p of ps){const u=cl((t-p.t0)/p.d),e=p.e,op=v=>e.setAttribute('opacity',v.toFixed(2));
    if(p.k==='pop'){op(cl(u*1.6)*out);e.setAttribute('transform',`translate(${p.c[0]} ${p.c[1]}) scale(${(.6+.4*back(u)).toFixed(3)}) translate(${-p.c[0]} ${-p.c[1]})`)}
    else if(p.k==='fade')op(ease(u)*out);
    else if(p.k==='grow'){const h=p.h*ease(u);e.setAttribute('height',h.toFixed(1));e.setAttribute('y',(p.y+p.h-h).toFixed(1));op(u>0?out:0)}
    else{e.setAttribute('stroke-dasharray','1');e.setAttribute('stroke-dashoffset',(1-ease(u)).toFixed(3));op(u>0?out:0)}}}
let t=RM?END:0,on=!RM,seen=false,run=false,last=0;
function tick(now){if(!on||!seen){run=false;return}t=(t+Math.min(.05,(now-last)/1000))%T;last=now;draw(t);requestAnimationFrame(tick)}
function go(){btn.textContent=on?'Pause':'Play';if(on&&seen&&!run){run=true;last=performance.now();requestAnimationFrame(tick)}}
btn.addEventListener('click',()=>{on=!on;go()});
new IntersectionObserver(([e])=>{seen=e.isIntersecting;go()},{threshold:.3}).observe(fig);
draw(t);go()})})();
</script>"""

single_pass = lambda: levels()
rollout = lambda: levels(True)

def task_fig():
    """Above step 1. The test, with a real clip: context in, prediction out, then the distance to a possible and an impossible future."""
    vid = lambda k, lab: (f'<video data-k="{k}" muted playsinline preload="metadata" poster="videos/tobereal_ball_{k}.jpg" aria-label="{lab}">'
                          f'<source src="videos/tobereal_ball_{k}.mp4" type="video/mp4"></video>')
    grid = ''.join(f'<i style="opacity:{a}"></i>' for a in [.35, .8, .55, 1, .45, .7, .9, .4, .6, 1, .5, .75, .65, .45, .85, .55, .95, .6])
    return ('<div class="tk" id="tk" data-seq data-phase="0">'
            '<div class="tk-c"><p><b>The model watches a context clip.</b></p>'
            f'<div class="pic"><figure>{vid("ctx", "Context clip: a ball rolls behind a basket and is hidden when the clip ends.")}<figcaption>Context clip</figcaption></figure></div></div>'
            '<div class="tk-m"><p><b>It predicts what comes next, as pixels or tokens.</b></p>'
            f'<div class="pic"><span class="wm">World model</span><span class="dn" aria-hidden="true"></span><span class="pr" aria-hidden="true">{grid}</span>'
            '<span class="cap">Predicted future</span></div></div>'
            '<div class="tk-f"><p><b>We compare the prediction with two real futures.</b></p>'
            f'<div class="pic"><figure class="pos">{vid("pos", "Possible future: the ball rolls out on the other side of the basket.")}<figcaption>Possible future</figcaption></figure>'
            f'<figure class="imp">{vid("imp", "Impossible future: the ball never comes out.")}<figcaption>Impossible future</figcaption></figure>'
            '<p class="rule"><em>Right when</em><span class="pos">distance to possible</span><b aria-label="is smaller than">&lt;</b>'
            '<span class="imp">distance to impossible</span></p></div></div>'
            '<button class="vc tk-ctl" type="button">Pause</button></div>')

POSTER2_CSS = r"""
/* Colour. One colour per idea, the same in every figure. */
:root{--ball:#F4683A;--blue:#2F6FEB;--violet:#7B57E0;--slate:#B4C0D6;--yes:#1F8A4C;--no:#C81E36}
.sw.empty{background:var(--slate)}.sw.enc{background:var(--blue)}.sw.pred{background:var(--violet)}
/* The step label is a filled pill, the same shape as the current step in the navigation at the bottom.
   It differs from the headline below it in form, not only in size. */
.k,.card .k{width:fit-content;gap:11px;padding:7px 20px 7px 7px;border-radius:99px;background:var(--ink);color:var(--paper);
  font-weight:700;font-size:clamp(19px,1.9vw,24px);line-height:1;letter-spacing:-.01em;text-transform:none}
.k b{width:clamp(34px,3vw,40px);height:clamp(34px,3vw,40px);background:var(--paper);color:var(--ink);font-size:clamp(18px,1.8vw,22px)}
.card.mid .k{padding:9px 18px;background:none;color:var(--ink);border:2px solid var(--ink)}
.card h3{margin-top:22px}
.card .fig svg.msvg{max-width:600px}
/* Steps 1 to 4: every figure box is as wide as the V-JEPA 2 one, wider than the column of text, and its drawing grows with it */
.card:not(.c5){min-width:0}
.card:not(.c5) .fig{width:max(100%,min(1080px,100vw - 2*clamp(20px,4vw,64px) - 12px));margin-left:50%;transform:translateX(-50%)}
.card:not(.c5) .fig svg{max-width:760px}
.card:not(.c5) .fig svg.msvg{max-width:860px}
/* Step 3 has the same frames as step 4 at the same scale, and is a little wider. On a phone its labels are set larger so they stay readable. */
.card .fig.lvf{padding:clamp(16px,2.6vw,32px)}
.card:not(.c5) .fig svg.asvg{max-width:900px}
@media(max-width:760px){.fig svg.asvg .s{font-size:16px}.fig svg.asvg .l{font-size:16px}}
/* The V-JEPA 2 loop */
.card.mid .fig{position:relative;padding:clamp(30px,3.6vw,52px) clamp(20px,3.6vw,52px)}
.card .fig svg.ov{max-width:none}
.card .fig svg.ov.tallonly{max-width:360px}
.fig svg.ov.wideonly .l{font-size:18px}.fig svg.ov.wideonly .s{font-size:15px}.fig svg.ov.wideonly .m{font-size:22px}
.fig svg.ov.tallonly .m{font-size:18px}
.fig.reel{position:relative}
@media(max-width:760px){.card .fig.reel{padding-top:54px}}
.ov-ctl{position:absolute;right:12px;top:12px;min-height:32px;padding:0 12px;border:1.5px solid var(--ink);border-radius:9px;background:var(--paper);font-weight:600;font-size:14px;line-height:1}
@media(hover:hover){.ov-ctl:hover{background:var(--ink);color:var(--paper)}}
.big .was{color:#9AA6BC}
.fig .hid{font-weight:700}
.big svg{color:var(--ball)}
/* The test, above the five steps: three columns, each a sentence and then its picture. */
.test{padding-top:clamp(64px,8vw,112px)}
.test .sec,.test .lede{text-align:center;margin-left:auto;margin-right:auto}
.tk{position:relative;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,.58fr) minmax(0,1.34fr);grid-template-rows:auto auto;
  gap:18px clamp(40px,5vw,64px);max-width:1120px;margin:clamp(36px,4.5vw,56px) auto 0;padding:clamp(20px,2.6vw,34px);background:var(--mist);border-radius:14px}
.tk>div{display:grid;grid-template-rows:subgrid;grid-row:span 2;position:relative}
.tk>div>p{font-size:clamp(16px,1.25vw,18px);line-height:1.4;text-wrap:pretty}
.tk b{font-weight:700}
.tk .pic{position:relative;align-self:start}
.tk figure{margin:0}
.tk video{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:10px;border:2.5px solid var(--ink);background:#fff;transition:opacity .25s}
.tk figcaption,.tk .cap{display:block;font-weight:700;font-size:14.5px;line-height:1.2;margin-top:8px;text-align:center}
/* An arrow in the gap before the second and the third column, level with the middle of the first video */
.tk>div+div .pic::before{content:"";position:absolute;right:calc(100% + 13px);top:clamp(40px,7vw,86px);width:clamp(16px,2.4vw,36px);height:14px;
  background:linear-gradient(var(--ink),var(--ink)) 0 50%/calc(100% - 3px) 3px no-repeat}
.tk>div+div .pic::after{content:"";position:absolute;right:calc(100% + 15px);top:calc(clamp(40px,7vw,86px) + 2px);width:8px;height:8px;border:solid var(--ink);border-width:3px 3px 0 0;transform:rotate(45deg)}
.tk-m .pic{display:flex;flex-direction:column;align-items:center}
.wm{display:block;width:100%;font-weight:700;font-size:16px;line-height:1;text-align:center;color:#fff;background:var(--ink);border-radius:10px;padding:15px 6px}
.dn{width:3px;height:18px;background:var(--ink);margin:4px 0 9px;position:relative}
.dn::after{content:"";position:absolute;left:-4px;bottom:-3px;width:8px;height:8px;border:solid var(--ink);border-width:0 3px 3px 0;transform:rotate(45deg)}
.pr{display:grid;grid-template-columns:repeat(6,1fr);gap:4px;width:100%;padding:8px;background:#fff;border:2.5px dashed var(--violet);border-radius:10px}
.pr i{aspect-ratio:1;border-radius:3px;background:var(--violet)}
.tk-f .pic{display:grid;grid-template-columns:1fr 1fr;gap:10px 12px}
.tk .pos video{border-color:var(--yes);border-width:4px}.tk .imp video{border-color:var(--no);border-width:4px}
.tk .pos figcaption{color:var(--yes)}.tk .imp figcaption{color:var(--no)}
.tk[data-phase="0"] .tk-f video{opacity:.5}
.rule{grid-column:1/-1;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:6px 9px;font-weight:700;font-size:14.5px;line-height:1;margin-top:6px}
.rule span{padding:8px 11px;border-radius:99px;color:#fff}
.rule .pos{background:var(--yes)}.rule .imp{background:var(--no)}
.rule b{font-size:20px;font-weight:800}
.rule em{font-style:normal;flex-basis:100%;text-align:center;font-size:15.5px}
.tk-ctl{position:absolute;right:clamp(20px,2.6vw,34px);bottom:calc(100% + 8px);min-height:34px;padding:0 13px;border:1.5px solid var(--ink);border-radius:9px;background:var(--paper);font-weight:600;font-size:14px;line-height:1}
@media(hover:hover){.tk-ctl:hover{background:var(--ink);color:var(--paper)}}
/* ToBeBench: one row per scenario. Words on the left, the picture on the right. */
.bench{padding-top:clamp(84px,10vw,150px)}
.bench .sec,.bench .lede{text-align:center;margin-left:auto;margin-right:auto}
.bench .sec{display:flex;justify-content:center;align-items:center;gap:.26em;white-space:nowrap}
.bench .sec .mark{flex:none;width:.86em;height:.86em}
.scn{display:grid;gap:clamp(16px,2vw,24px);max-width:1120px;margin:clamp(36px,4.5vw,56px) auto 0}
.sc{display:grid;grid-template-columns:minmax(0,.5fr) minmax(0,1fr);gap:clamp(20px,3.6vw,52px);align-items:center;background:var(--mist);border-radius:14px;padding:clamp(20px,2.8vw,36px)}
.sn{display:inline-block;font-weight:700;font-size:14.5px;line-height:1;border:1.5px solid var(--ink);border-radius:99px;padding:7px 12px;background:var(--paper)}
.sc h3{display:flex;align-items:center;gap:12px;font-weight:800;font-size:clamp(30px,3.4vw,46px);line-height:1;letter-spacing:-.03em;margin-top:14px}
.sc h3 .sw{flex:none;width:.55em;height:.55em;border-width:2.5px;border-radius:5px}
.sc .txt p{font-size:clamp(17px,1.35vw,20px);line-height:1.4;margin-top:12px;max-width:22em}
.sc .txt .g{color:var(--yes)}.sc .txt .r{color:var(--no)}
.bench>.dt{text-align:center;margin-top:22px}
/* Real clips: the frame, the label on a clip, and the colours of a possible and an impossible future */
.clips video{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:10px;border:2.5px solid var(--ink);background:#fff;transition:opacity .25s}
.clips figure{position:relative;margin:0}
.clips .pos video{border-color:var(--yes);border-width:4px}.clips .imp video{border-color:var(--no);border-width:4px}
[data-phase="0"] .fut video{opacity:.5}
.clips .chip{position:absolute;left:8px;top:8px;margin:0;padding:5px 9px;border-radius:99px;background:var(--ink);color:#fff;font-weight:700;font-size:12.5px;line-height:1;text-align:left}
.clips .pos>.chip{background:var(--yes)}.clips .imp>.chip{background:var(--no)}
.vb{min-height:32px;padding:0 12px;border:1.5px solid var(--ink);border-radius:9px;background:var(--paper);font-weight:600;font-size:14px;line-height:1}
@media(hover:hover){.vb:hover{background:var(--ink);color:var(--paper)}}
/* One scenario: context clip, arrow, prediction, two lines, two futures */
.sv{display:grid;grid-template-columns:minmax(0,1.22fr) 26px 60px 72px minmax(0,1fr);align-items:center;column-gap:8px}
.sv-a{height:14px;position:relative;background:linear-gradient(var(--ink),var(--ink)) 0 50%/calc(100% - 3px) 3px no-repeat}
.sv-a::after{content:"";position:absolute;right:2px;top:3px;width:8px;height:8px;border:solid var(--ink);border-width:3px 3px 0 0;transform:rotate(45deg)}
.sv-p{position:relative}
.sv-p .pr{grid-template-columns:repeat(3,1fr);gap:3px;padding:6px}
.sv-p .cap{position:absolute;left:50%;top:calc(100% + 7px);transform:translateX(-50%);font-weight:700;font-size:13px;line-height:1;white-space:nowrap}
.sv-l{position:relative;align-self:stretch}
.sv-l svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.sv-l .tallonly{display:none}
.sv-l span{position:absolute;right:3px;font-weight:700;font-size:12.5px;line-height:1}
.sv-l .g{color:var(--yes);top:calc(23.6% - 24px)}.sv-l .r{color:var(--no);bottom:calc(23.6% - 24px)}
.sv-f{display:grid;gap:12px}
/* The scoring rule, under the picture of the two distances */
.sv-r{grid-column:1/-1;display:flex;align-items:center;justify-content:center;gap:9px;margin-top:clamp(16px,2vw,24px);font-weight:700;font-size:clamp(16px,1.3vw,19px);line-height:1.3;text-wrap:balance}
.sv-r svg{flex:none;width:1.3em;height:1.3em}.sv-r b{color:var(--yes);font-weight:800}
.sc .vb{margin-top:18px}
/* The four parts of ToBeBench */
.parts{max-width:1120px;margin:clamp(16px,2vw,24px) auto 0;background:var(--mist);border-radius:14px;padding:clamp(20px,2.8vw,36px)}
.ph{display:flex;align-items:center;justify-content:space-between;gap:12px;font-size:clamp(17px,1.35vw,20px);line-height:1.3}
.ph b{font-weight:700}
.pg{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:clamp(10px,1.6vw,20px);margin-top:18px}
.parts video{aspect-ratio:4/3}
.pg figure:first-child video{object-position:50% 100%}   /* the cube ends low in its frame */
.pg figcaption{margin-top:10px;font-size:15px;line-height:1.3}
.pg figcaption b{display:block;font-weight:700;font-size:17px}
/* Clips side by side inside a figure box: predictions decoded to pixels, and a training pair */
.card .fh{font-weight:700;font-size:16px;line-height:1.3;max-width:none;margin:0 0 16px;text-align:center}
.dg{display:grid;gap:clamp(10px,1.6vw,18px);margin:0 auto}
.dg.two{grid-template-columns:1fr 1fr;max-width:620px}.dg.quad{grid-template-columns:1fr 1fr}.dg.three{grid-template-columns:repeat(3,1fr);max-width:600px}
.card:not(.c5) .dg.quad{grid-template-columns:repeat(4,1fr)}
.dec .fn{max-width:62ch;margin:clamp(16px,2vw,24px) auto 0;padding:13px 18px;background:#fff;border:2px solid var(--ink);border-radius:10px;font-size:clamp(16px,1.25vw,18px);line-height:1.45;font-weight:500;color:var(--ink);text-align:center;text-wrap:pretty}
.dec .fn b{font-weight:800}
/* The question step 1 ends on, which the next steps answer */
.card .ask{font-weight:800;font-size:clamp(26px,3.1vw,42px);line-height:1.12;letter-spacing:-.03em;text-align:center;text-wrap:balance;max-width:none;margin-top:clamp(28px,3.4vw,44px)}
.ask span{white-space:nowrap}.ask .sw{display:inline-block;width:.52em;height:.52em;margin-right:.2em;border-width:2.5px;border-radius:5px;vertical-align:.06em}
/* A block inside the details: a heading, a sentence, a picture and its result */
.dt-x{max-width:680px;margin:26px auto 0;text-align:left}
.dt-x h4{margin:0;font-weight:800;font-size:clamp(21px,2vw,27px);line-height:1.15;letter-spacing:-.02em;text-wrap:balance}
.dt-x p{font-size:clamp(16px,1.25vw,18px);line-height:1.5;margin-top:10px;max-width:none;color:var(--ink)}
.card .dt .fig.dfig{width:auto;margin:18px 0 0;transform:none;padding:clamp(16px,2.4vw,28px)}
.card .dt .fig.dfig svg{max-width:none}
.dt .dt-x+ul{max-width:680px;margin-top:18px}
.dt-x .dres{margin-top:16px;font-size:clamp(17px,1.4vw,20px);font-weight:500}.dt-x .dres b{font-weight:800}
/* Step 1: one drawing per scenario, side by side, and one above the other on a phone */
.pkg{display:grid;grid-template-columns:1fr 1fr;gap:clamp(20px,5vw,72px);max-width:840px;margin:0 auto}
.card .fig .pkg svg.pks{max-width:none;width:100%}
.card .fig .pks .v{font-size:14.5px;stroke-width:4px}.fig .pks .x{font-weight:600;font-size:9.5px;text-anchor:middle}.fig .pks .x.st{text-anchor:start}
@media(max-width:760px){.pkg{grid-template-columns:1fr;max-width:330px;gap:40px}}
.dg.sq video{aspect-ratio:1}.dg.r43 video{aspect-ratio:4/3}
.dg figcaption{margin-top:9px;font-weight:700;font-size:15px;line-height:1.25;color:var(--ink);text-align:center;text-wrap:balance}
.dec .chip i{font-style:normal}.dec .chip b{display:none;font-weight:700}
.dec.pred .chip i{display:none}.dec.pred .chip b{display:inline}
.dec.pred .pd .chip{background:var(--violet)}
.dec.pred .pd video{border-color:var(--violet);border-style:dashed;border-width:3.5px}
@media(max-width:760px){
  .sv{grid-template-columns:1fr;justify-items:center;max-width:440px;margin:0 auto}
  .sv-c,.sv-f{width:100%}
  .sv-a{width:14px;height:22px;margin:8px 0;background:linear-gradient(var(--ink),var(--ink)) 50% 0/3px calc(100% - 3px) no-repeat}
  .sv-a::after{right:3px;top:auto;bottom:2px;transform:rotate(135deg)}
  .sv-p{width:62px}
  .sv-p .cap{left:calc(100% + 9px);top:50%;transform:translateY(-50%)}
  .sv-l{width:100%;height:46px}
  .sv-l .wideonly{display:none}.sv-l .tallonly{display:block}
  .sv-l .g{right:auto;left:7%;top:12px}.sv-l .r{right:7%;bottom:auto;top:12px}
  .sv-f{grid-template-columns:1fr 1fr;gap:10px}
  .pg{grid-template-columns:1fr 1fr;gap:16px 10px}
  .clips .chip{left:6px;top:6px;font-size:11.5px;padding:4px 7px}
  .card:not(.c5) .dg.quad{grid-template-columns:1fr 1fr}
}
/* Details: closed by default. The button says what it will do. */
.dt{margin-top:20px}
.dt summary{display:inline-flex;align-items:center;gap:8px;cursor:pointer;font-weight:600;font-size:14.5px;line-height:1;padding:10px 14px 10px 12px;border:1.5px solid var(--ink);border-radius:9px;list-style:none;background:var(--paper)}
.dt summary::-webkit-details-marker{display:none}
.dt summary::before{content:"";width:11px;height:11px;background:linear-gradient(currentColor,currentColor) 50%/100% 2px no-repeat,linear-gradient(currentColor,currentColor) 50%/2px 100% no-repeat}
.dt[open] summary::before{background:linear-gradient(currentColor,currentColor) 50%/100% 2px no-repeat}
.dt-c,.dt[open] .dt-o{display:none}.dt[open] .dt-c{display:inline}
.dt[open] summary{background:var(--ink);color:var(--paper)}
@media(hover:hover){.dt:not([open]) summary:hover{background:var(--mist)}}
.dt ul{list-style:none;margin:16px auto 0;padding:0;max-width:33em;text-align:left;display:grid;gap:9px}
.dt li{position:relative;padding-left:17px;font-size:15.5px;line-height:1.45;color:#34415A}
.dt li::before{content:"";position:absolute;left:1px;top:.6em;width:6px;height:6px;border-radius:50%;background:var(--ink)}
.card .fig+.fig{margin-top:14px}
.card .but{margin-top:18px}
.stage h4+.fig{margin-top:22px}
@media(max-width:1000px){.sc{grid-template-columns:1fr}}
@media(max-width:900px){
  .tk{grid-template-columns:1fr;grid-template-rows:none;gap:44px;max-width:520px}
  .tk>div{display:block}.tk .pic{margin-top:14px}
  .tk>div+div .pic::before,.tk>div+div .pic::after{display:none}
  .tk>div+div::before{content:"";position:absolute;left:50%;top:-33px;width:3px;height:20px;background:var(--ink)}
  .tk>div+div::after{content:"";position:absolute;left:calc(50% - 4px);top:-23px;width:8px;height:8px;border:solid var(--ink);border-width:0 3px 3px 0;transform:rotate(45deg)}
  .tk-m .pic{max-width:240px;margin-left:auto;margin-right:auto}
}
@media(prefers-reduced-motion:reduce){.tk video{transition:none}}
"""
CLIP_JS = r"""<script>
/* Real clips. Two kinds of group, each with its own Pause button, playing only while it is on screen.
   data-seq: the context clip plays, then the futures play together, then it starts again.
   data-vg: all clips start together and start again together. With data-split, the group gets the class "pred" once the clips are past the context.
   With reduced motion nothing plays until Play is pressed, and the posters show. */
(()=>{const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const ready=v=>v.readyState>2?Promise.resolve():new Promise(r=>{v.addEventListener('canplay',r,{once:true});setTimeout(r,1500);if(!v.dataset.l){v.dataset.l=1;v.preload='auto';v.load()}});
document.querySelectorAll('[data-seq],[data-vg]').forEach(box=>{
const all=[...box.querySelectorAll('video')],btn=box.querySelector('.vc'),seq=box.hasAttribute('data-seq'),split=+box.dataset.split||0;
const sets=seq?[all.filter(v=>v.dataset.k==='ctx'),all.filter(v=>v.dataset.k!=='ctx')]:[all,all];
let on=!RM,seen=false,phase=0,timer=0,turn=0;
function start(ph){phase=ph;if(!ph||!seq)all.forEach(v=>{v.currentTime=0});box.dataset.phase=ph;go()}
function go(){clearTimeout(timer);const mine=++turn;btn.textContent=on?'Pause':'Play';
  if(!on||!seen){all.forEach(v=>v.pause());return}
  const now=sets[phase];if(now[0].ended)return start(seq?1-phase:0);
  Promise.all(now.map(ready)).then(()=>{if(mine===turn)now.forEach(v=>{const r=v.play();if(r)r.catch(()=>{})})})}
sets[0][0].addEventListener('ended',()=>{timer=setTimeout(()=>start(seq?1:0),seq?450:1200)});
if(seq)sets[1][0].addEventListener('ended',()=>{timer=setTimeout(()=>start(0),1500)});
if(split){const lead=all[0];lead.addEventListener('timeupdate',()=>box.classList.toggle('pred',lead.currentTime>=split));if(RM)box.classList.add('pred')}
btn.addEventListener('click',()=>{on=!on;go()});
new IntersectionObserver(([e])=>{seen=e.isIntersecting;go()},{threshold:.25}).observe(box);
box.dataset.phase=0;go()})})();
</script>"""

def poster():
    k = lambda n, t: f'<p class="k"><b>{n}</b>{t}</p>'
    big = lambda a, b: f'<p class="big"><span class="was">{a}</span>{ARR}{b}</p>'
    probe = bars([('Shape', [98, 45]), ('Color', [83, 9])], ['enc', 'pred'], W=360, bw=56, gap=8, H=120,
                 label='How well the hidden object can be read out. Shape: 98 percent from the encoder, 45 from the predictor. Color: 83 and 9.')
    # The same four bars after each stage. Real video is dashed while it is still below chance, and solid once it is not.
    stage = lambda p, r, i, real, st, when: bars(
        [('ToBeSyn-P', [p]), ('ToBeSyn-R', [r]), ('IntPhys', [i]), ('ToBeReal', [real])], ['ball', 'ball', 'ball', st], chance=50, bw=56, H=120, each=True,
        supers=[(0, 3, 'Synthetic scenes'), (3, 4, 'Real video')],
        label=f'Reappear accuracy of ARP {when}. ToBeSyn-P {p} percent, ToBeSyn-R {r}, IntPhys {i}, ToBeReal {real}. Chance is 50.')
    hm = bars([('Original predictor', [31.3]), ('ARP', [71.8]), ('ARP + impossible futures', [86.0])], ['line', 'predlite', 'pred'], chance=50, bw=64, H=130, each=True,
              label='Benchmark-averaged harmonic mean. Original predictor 31.3 percent, ARP 71.8, ARP with impossible-future post-training 86.0. Chance is 50.')
    return COVER_CSS + TASK_CSS + POSTER_CSS + POSTER2_CSS, (
        '<div class="wide" id="read">'
        # the test
        '<section class="test" aria-labelledby="test"><h2 class="sec" id="test">One clip, two futures</h2>'
        '<p class="lede">Which real future is a world model’s prediction closer to?</p>'
        f'{task_fig()}</section>{bench()}'
        '<section class="post" aria-labelledby="story"><h2 class="sec" id="story">The paper in five steps</h2>'
        '<p class="lede">Video world models lose track of hidden objects. Here is why, and what fixes it.</p><div class="board">'
        # 1. the problem
        f'<article class="card" id="s1">{k(1,"The problem")}<h3>All four models favor the future without the object.</h3>'
        f'<div class="fig reel" id="pk">{picks()}<button class="ov-ctl" type="button">Pause</button></div>'
        + dt('Candidates: the true continuation, disappearance, and alternative motions such as flying upward.',
             'The selection rates are averaged over V-JEPA 2, V-JEPA 2.1, DINO-Foresight and Cosmos-4B.',
             'The loop above: its drawings show the result, they are not data. The thick line marks the nearer future.',
             'Its bars: pairwise accuracy, averaged over ToBeSyn-P, ToBeSyn-R and ToBeReal. Chance is 50%.',
             more='<div class="dt-x"><h4>Which future does a prediction pick?</h4>'
                  '<p>Pairwise accuracy alone cannot tell a preference for disappearance from an error in the object’s motion. '
                  'So we give each prediction several candidate futures and retrieve the closest one.</p>'
                  f'<div class="fig dfig">{retrieved()}{retrieved(True)}</div>'
                  '<p class="dres"><b>88.0%</b> of the selections are disappearance. We call this tendency to favor futures without the occluded object <b>absence bias</b>.</p></div>')
        + '<p class="ask">Why do they favor it even in <span><i class="sw ball"></i>Reappear</span>?</p>'
        '<p class="note">We look for the answer in the Reappear scenario.</p>'
        + '</article>'
        # between 1 and 2: the model we open up
        '<article class="card mid"><p class="k">Before the why</p><h3>We open one model: V-JEPA 2.</h3>'
        '<p>An encoder turns the video into tokens. A predictor predicts the tokens of the future.</p>'
        f'<div class="fig" id="ov">{overview()}{overview(True)}<button class="ov-ctl" type="button">Pause</button></div></article>'
        # 2-3. why
        f'<article class="card" id="s2">{k(2,"Why")}<h3>The encoder retains the hidden object.</h3>'
        '<p>Its shape and color remain decodable from the encoder’s tokens, much less from the predictor’s.</p>'
        f'<div class="fig">{KEY(("enc", "Encoder (what it saw)"), ("pred", "Predictor (what it predicts)"))}{probe}</div>'
        f'{big("98%", "45%")}<p class="note">Shape, from the encoder and then from the predictor.</p>'
        + dt('Attentive-probe accuracy for V-JEPA 2 on ToBeSyn-P, with the object hidden when the context ends.',
             'Color drops from 83% to 9%.',
             'With no occlusion both are high: 99% and 95% from the encoder, 94% and 88% from the predictor.')
        + '</article>'
        f'<article class="card" id="s3">{k(3,"Why")}<h3>The predictor relies on the final block.</h3>'
        '<p>Its attention peaks on the final context block, where the object is already hidden.</p>'
        f'<div class="fig reel lvf">{single_pass()}<button class="ov-ctl" type="button">Pause</button></div>'
        f'{big("2.9%", "67.6%")}<p class="note">Reappear accuracy, after redirecting attention to earlier blocks.</p>'
        + dt('The predictor predicts every future block in a single pass.',
             'Attention: the mean weight from future positions to the tokens at the object’s location, per context block. '
             'The bars are a drawing of its shape. Measured: 0.007 on the first block, 0.064 on the final one.',
             'Blocking the final context block drops accuracy to near zero. Blocking an earlier block has little effect.',
             'The redirection uses the true object location, so it is a diagnosis and not a solution. No retraining.',
             'V-JEPA 2 on ToBeSyn-P.')
        + '</article>'
        # 4. sanity check
        f'<article class="card" id="s4">{k(4,"Sanity check")}<h3>One block at a time, the object comes back.</h3>'
        '<p>Every weight is frozen. Only the way it predicts changes.</p>'
        f'<div class="fig reel lvf">{rollout()}<button class="ov-ctl" type="button">Pause</button></div>'
        f'{big("2.9%", "99.0%")}<p class="note">Reappear accuracy on synthetic scenes. Real video stays below chance.</p>'
        + dt('Autoregressive-style prediction: each context block is encoded from past frames only, and each predicted block is fed back in to predict the next.',
             'Attention to the object’s location no longer peaks on the final block: 0.03 on the first context block (from 0.007) and 0.03 on the final one (from 0.064). The bars are a drawing.',
             'ToBeSyn-P: 2.9% to 99.0%. ToBeSyn-R: 5.9% to 99.0%.',
             'ToBeReal: 29.5% to 34.7%, still below chance.',
             'More training alone did not consistently help.')
        + '</article>'
        # 5. the fix
        f'<article class="card c5" id="s5">{k(5,"The fix")}<h3><span>So we train the predictor that way.</span> <span>Then we show it the impossible.</span></h3>'
        '<div class="stage"><span class="tag">Stage 1</span><h4>Train a rollout predictor (ARP) on natural video</h4>'
        f'<div class="fig">{stage(99.0, 98.0, 95.0, 36.8, "ballghost", "after training on natural video only")}</div>'
        '<p class="but">Synthetic scenes are solved. Real video is not: 36.8%.</p>'
        + dt('ARP is an autoregressive rollout predictor. It is trained from scratch on 785K natural videos, a 3.6% sample of V-JEPA 2’s own pretraining data.',
             'None of the videos is made to teach object permanence.',
             'Bars: Reappear accuracy. The original predictor scores 2.9% on ToBeSyn-P.',
             'Rollout predictors are known from robot planning: V-JEPA 2-AC trains one on robot data, with actions. Ours has no actions.')
        + '</div><p class="plus" aria-hidden="true">+</p>'
        '<div class="stage"><span class="tag">Stage 2</span><h4>Post-train with impossible futures</h4>'
        + pair()
        + f'<div class="fig">{stage(98.0, 97.1, 100.0, 71.6, "ball", "after post-training with impossible futures")}</div>'
        f'{big("36.8%", "71.6%")}<p class="note">Reappear accuracy on real video.</p>'
        + dt('ToBeSyn-Pair gives each context clip a possible and an impossible future: about 22K synthetic videos, 2.8% of the natural set.',
             'A surprise-margin loss pushes the prediction away from the impossible future.',
             'Post-training on possible futures alone reaches 53.7%.')
        + f'</div><hr><div class="stage"><h4>Across six benchmarks</h4><div class="fig">{hm}</div>'
        '<p class="note">Harmonic mean of Reappear and Empty accuracy.</p>'
        + dt('Averaged over the four parts of ToBeBench, IntPhys and IntPhys 2.',
             'All three bars share the frozen V-JEPA 2-h encoder. Both stages update only the predictor.',
             'Cosmos-4B reaches 37.7%.')
        + '</div><hr><div class="stage"><h4>Qualitative example: the predictions, decoded to pixels</h4>'
        + decoded('quad r43', 'One ToBeSyn-R sample', [
            ('dec_synr_real', 'Real video: a scooter drives across a lawn, a board rises and hides it, the board drops and the scooter drives on.', 'Real video', False),
            ('dec_synr_orig', 'The original predictor’s future, decoded to pixels: the board stays up and no scooter comes out.', 'Original predictor', True),
            ('dec_synr_arp', 'ARP’s future, decoded to pixels: the board drops and no scooter is behind it.', 'ARP', True),
            ('dec_synr_lsm', 'The future of ARP post-trained with impossible futures, decoded to pixels: the board drops and a blurred scooter drives on.', 'ARP + impossible futures', True)],
            '<b>For visualization only.</b> All three predict latent tokens, not pixels. We decode the tokens to pixels ourselves, so the frames are noisy.')
        + dt('Each clip shows 16 context frames, then 16 future frames: the real ones at the top left, decoded predictions in the other three.',
             'Accuracy is measured on the predicted tokens, not on these decoded frames.')
        + '</div></article>'
        '</div></section>'
        f'<section class="more" aria-label="Abstract"><details><summary>Read the abstract</summary>{abstract()}</details></section></div>'
        # Step navigation: a pill at the bottom of the window, shown once the reader has left the cover.
        '<nav class="steps" id="steps" aria-label="Steps of the paper"><a class="up" href="#" aria-label="Back to the top">'
        '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 16V4M4.5 9.5L10 4l5.5 5.5"/></svg></a>'
        + ''.join(f'<a href="#s{n}"><b>{n}</b><span>{t}</span></a>' for n, t in
                  [(1, 'The problem'), (2, 'Encoder'), (3, 'Final block'), (4, 'Sanity check'), (5, 'The fix')]) + '</nav>')

# ------------------------------------------------------------------ assemble
src = open(SRC, encoding='utf-8').read()
os.makedirs(OUT, exist_ok=True)
for name, build in [('v1-story', v1), ('v2-pinned', v2), ('v3-sheet', v3), ('v1-cover', v1cover), ('v4-poster', poster)]:
    css, body = build(); s = src
    cover = name in ('v1-cover', 'v4-poster')
    for a, b in [('</style>', CSS + css + '</style>'),
                 ('<main class="hero">', TOP + ('<main><div class="cover"><div class="hero">' if cover else '<main><div class="hero">')),
                 ('</main>', ('</div>' + GO + '</div>' if cover else '</div>') + body + '</main>'),
                 ('</body>', JS + (CLIP_JS + PK_JS + OV_JS + LV_JS if name == 'v4-poster' else '') + '</body>')]:
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    if name == 'v4-poster' and SITE:   # the poster is the real page; v1-cover is the longer version it replaced
        open(SITE, 'w', encoding='utf-8').write(s.replace('<!doctype html>', '<!doctype html>\n<!-- Generated by drafts/build_drafts.py from drafts/hero.html. Edit those, not this file. -->', 1))
        print(SITE, len(s))
    for icon in ('favicon.svg', 'favicon.png', 'apple-touch-icon.png'):   # drafts sit one folder down
        assert f'href="{icon}' in s, icon
        s = s.replace(f'href="{icon}', f'href="../{icon}')
    assert s.count('fonts/schibsted-grotesk') == 2      # the preload and the @font-face
    s = s.replace('fonts/schibsted-grotesk', '../fonts/schibsted-grotesk')
    s = s.replace('"videos/', '"../videos/')
    open(os.path.join(OUT, name + '.html'), 'w', encoding='utf-8').write(s)
    print(name, len(s))
