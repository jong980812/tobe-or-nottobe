#!/usr/bin/env python3
"""Builds the page from the hero plus the sections below it (abstract to Diagnosing).
   Usage, from the repo root:  python3 drafts/build_drafts.py drafts/hero.html drafts index.html
   Reads the hero-only page (drafts/hero.html) and writes index.html (the "cover" layout) and,
   in drafts/, v1-cover.html plus three earlier layout options (v1-story, v2-pinned, v3-sheet).
   Edit hero.html or this file, not index.html. Every number comes from the paper's final source."""
import sys, os, html
SRC, OUT = sys.argv[1], sys.argv[2]
SITE = sys.argv[3] if len(sys.argv) > 3 else None   # where to write the real page
INK, ORANGE, TINT = '#15223B', '#F4683A', '#DCE2EC'

# ------------------------------------------------------------------ pictograms
def frame(x, y, state, w=104):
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
    if state == 'fly': g.append(ball(96, 20) + f'<path d="M76 34Q82 22 86 20" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="3 3"/>')
    if state == 'ghost': g.append(f'<circle cx="98" cy="46.5" r="8" fill="none" stroke="{INK}" stroke-width="2.5" stroke-dasharray="4.4 3"/>')
    if state != 'noscreen': g.append(f'<rect x="50" y="20" width="22" height="42" rx="2.5" fill="{INK}"/>')
    else: g.append(ball(60))
    g.append(f'<rect x="1" y="1" width="118" height="74" rx="7" fill="none" stroke="{INK}" stroke-width="2"/></g>')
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
         'ghost': f'fill="none" stroke="{INK}" stroke-width="2.5" stroke-dasharray="7 4.4"'}[style]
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
.board{display:grid;max-width:760px;margin:clamp(64px,8vw,104px) auto 0}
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
.card p{font-size:clamp(17px,1.35vw,20px);line-height:1.45;max-width:32em;margin:14px auto 0;text-wrap:pretty}
.card .fig{margin-top:30px;padding:clamp(22px,3.4vw,44px)}
.card .fig svg{max-width:500px;margin:0 auto}
.card .fig .v{font-weight:800;font-size:18px;paint-order:stroke;stroke:var(--mist);stroke-width:6px;stroke-linejoin:round}   /* a value that sits on the chance line stays readable */
.card .big{display:flex;align-items:center;justify-content:center;gap:.28em;font-weight:800;font-size:clamp(48px,6.2vw,86px);line-height:1;letter-spacing:-.035em;white-space:nowrap;margin-top:28px;max-width:none}
.big svg{width:.72em;height:auto;flex:none;fill:none;stroke:currentColor;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}
.card .note{font-size:15px;line-height:1.4;margin-top:10px}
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
def poster():
    k = lambda n, t: f'<p class="k"><b>{n}</b>{t}</p>'
    probe = bars([('Shape', [98, 45]), ('Color', [83, 9])], ['ink', 'line'], W=360, bw=56, gap=8, H=120,
                 label='How well the hidden object can be read out. Shape: 98 percent from what the model saw, 45 from what it predicts. Color: 83 and 9.')
    # The same four bars after each stage. Real video is dashed while it is still below chance, and solid once it is not.
    stage = lambda p, r, i, real, st, when: bars(
        [('ToBeSyn-P', [p]), ('ToBeSyn-R', [r]), ('IntPhys', [i]), ('ToBeReal', [real])], ['ink', 'ink', 'ink', st], chance=50, bw=56, H=120, each=True,
        supers=[(0, 3, 'Synthetic scenes'), (3, 4, 'Real video')],
        label=f'Reappear accuracy of ARP {when}. ToBeSyn-P {p} percent, ToBeSyn-R {r}, IntPhys {i}, ToBeReal {real}. Chance is 50.')
    hm = bars([('Original predictor', [31.3]), ('ARP', [71.8]), ('ARP + impossible futures', [86.0])], ['line', 'line', 'ink'], chance=50, bw=64, H=130, each=True,
              label='Benchmark-averaged harmonic mean. Original predictor 31.3 percent, ARP 71.8, ARP with impossible-future post-training 86.0. Chance is 50.')
    return COVER_CSS + TASK_CSS + POSTER_CSS, (
        '<div class="wide" id="read"><section class="post" aria-labelledby="story"><h2 class="sec" id="story">The paper in five steps</h2>'
        '<p class="lede">Video world models lose track of hidden objects. Here is why, and what fixes it.</p><div class="board">'
        # 1. the problem
        f'<article class="card" id="s1">{k(1,"The problem")}<h3>Every model we tested expects the hidden object to be gone.</h3>'
        '<p>An object is hidden when the clip ends. Should it come back? Four video world models all answer worse than a coin flip.</p>'
        f'<div class="fig">{KEY(("ball", "Hidden object: expects it back"), ("ink", "Empty scene: expects nothing"))}{ASYM}</div>'
        '<p class="big">88.0%</p><p class="note">of their predictions sit closest to “it is gone”.</p></article>'
        # 2-4. why
        f'<article class="card" id="s2">{k(2,"Why")}<h3>The object is still inside the model.</h3>'
        '<p>In V-JEPA 2, shape and color can still be read from what it saw. They are mostly lost in what it predicts.</p>'
        f'<div class="fig">{KEY(("ink", "What it saw"), ("line", "What it predicts"))}{probe}</div>'
        f'<p class="big">98%{ARR}45%</p><p class="note">Shape of the hidden object, seen and then predicted.</p></article>'
        f'<article class="card" id="s3">{k(3,"Why")}<h3>The predictor stares at the last frame.</h3>'
        '<p>Its attention piles onto the final block, where the object is hidden. Pointing it back at earlier frames brings much of the accuracy back.</p>'
        f'<div class="fig">{blocks_small()}</div>'
        f'<p class="big">2.9%{ARR}67.6%</p><p class="note">This uses the true object location, so it is a test and not a fix.</p></article>'
        f'<article class="card" id="s4">{k(4,"Why")}<h3>Predicting one block at a time fixes it, with no training.</h3>'
        '<p>More training did not reliably help. Changing how it predicts did: with every weight frozen, each predicted block is fed back in to predict the next.</p>'
        f'<div class="fig">{chain()}</div>'
        f'<p class="big">2.9%{ARR}99.0%</p><p class="note">Synthetic scenes. On real video it stays below chance: 29.5% to 34.7%.</p></article>'
        # 5. the fix
        f'<article class="card c5" id="s5">{k(5,"The fix")}<h3>So we train the predictor that way, and show it the impossible.</h3>'
        '<div class="stage"><span class="tag">Stage 1</span><h4>Train a rollout predictor on natural video</h4>'
        '<p>ARP is an autoregressive rollout predictor. We train it from scratch on 785K natural videos, a 3.6% sample of V-JEPA 2’s own pretraining data. '
        'None of them is made to teach object permanence.</p>'
        f'<div class="fig">{stage(99.0, 98.0, 95.0, 36.8, "ghost", "after training on natural video only")}</div>'
        '<p class="note">How often ARP expects the hidden object back. The original predictor scores 2.9% on ToBeSyn-P.</p>'
        '<p class="but">Synthetic scenes are solved. Real video is not: 36.8%, still below chance.</p>'
        '<p class="aside">Rollout predictors are known from robot planning: V-JEPA 2-AC trains one on robot data, with actions. '
        'Ours has no actions and learns from natural video alone.</p></div>'
        '<p class="plus" aria-hidden="true">+</p>'
        '<div class="stage"><span class="tag">Stage 2</span><h4>Post-train with impossible futures</h4>'
        '<p>ToBeSyn-Pair gives each clip a possible and an impossible future. It has about 22K synthetic videos, 2.8% of the natural set. '
        'A surprise-margin loss pushes the prediction away from the impossible one.</p>'
        f'<div class="fig">{stage(98.0, 97.1, 100.0, 71.6, "ink", "after post-training with impossible futures")}</div>'
        f'<p class="big">36.8%{ARR}71.6%</p><p class="note">Real video (ToBeReal) crosses chance. Post-training on possible futures alone reaches 53.7%.</p></div>'
        f'<hr><div class="stage"><h4>Across six benchmarks</h4><div class="fig">{hm}</div>'
        '<p class="note">Harmonic mean of Reappear and Empty accuracy, averaged over ToBeBench, IntPhys and IntPhys 2. All three share the frozen V-JEPA 2-h encoder. '
        'Cosmos-4B reaches 37.7%.</p></div>'
        '<p class="note">Both stages update only the predictor. The encoder stays frozen.</p></article>'
        '</div></section>'
        f'<section class="more" aria-label="Abstract"><details><summary>Read the abstract</summary>{abstract()}</details></section></div>'
        # Step navigation: a pill at the bottom of the window, shown once the reader has left the cover.
        '<nav class="steps" id="steps" aria-label="Steps of the paper"><a class="up" href="#" aria-label="Back to the top">'
        '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 16V4M4.5 9.5L10 4l5.5 5.5"/></svg></a>'
        + ''.join(f'<a href="#s{n}"><b>{n}</b><span>{t}</span></a>' for n, t in
                  [(1, 'The problem'), (2, 'Still inside'), (3, 'Last frame'), (4, 'Step by step'), (5, 'The fix')]) + '</nav>')

# ------------------------------------------------------------------ assemble
src = open(SRC, encoding='utf-8').read()
os.makedirs(OUT, exist_ok=True)
for name, build in [('v1-story', v1), ('v2-pinned', v2), ('v3-sheet', v3), ('v1-cover', v1cover), ('v4-poster', poster)]:
    css, body = build(); s = src
    cover = name in ('v1-cover', 'v4-poster')
    for a, b in [('</style>', CSS + css + '</style>'),
                 ('<main class="hero">', TOP + ('<main><div class="cover"><div class="hero">' if cover else '<main><div class="hero">')),
                 ('</main>', ('</div>' + GO + '</div>' if cover else '</div>') + body + '</main>'), ('</body>', JS + '</body>')]:
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    if name == 'v4-poster' and SITE:   # the poster is the real page; v1-cover is the longer version it replaced
        open(SITE, 'w', encoding='utf-8').write(s.replace('<!doctype html>', '<!doctype html>\n<!-- Generated by drafts/build_drafts.py from drafts/hero.html. Edit those, not this file. -->', 1))
        print(SITE, len(s))
    for icon in ('favicon.svg', 'favicon.png', 'apple-touch-icon.png'):   # drafts sit one folder down
        assert f'href="{icon}' in s, icon
        s = s.replace(f'href="{icon}', f'href="../{icon}')
    open(os.path.join(OUT, name + '.html'), 'w', encoding='utf-8').write(s)
    print(name, len(s))
