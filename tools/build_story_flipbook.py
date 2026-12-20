"""Build an illustrated flipbook page for a short story (standard library only).

The story text is read from its journal essay page, split into chapters at each <h2>, and laid
out as book pages with the chapter illustrations between them. The page works without JS (the
pages stack); assets/flipbook.js turns it into a book.

    python tools/build_story_flipbook.py the-illusion-of-the-level-up

To add a story, add an entry to STORIES (images live in /media/stories/<slug>/), run this script,
then run tools/build_header.py, tools/build_search_index.py and tools/build_sitemap.py.
"""
import html
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://www.katoyapalmer.com'

STORIES = {
    'the-illusion-of-the-level-up': {
        'source': 'journal/the-illusion-of-the-level-up.html',
        'title': 'The Illusion of the Level-Up',
        'dek': 'A modern holiday haunting',
        'description': 'The illustrated edition of a modern holiday haunting: four ghosts, one influencer, '
                       'and The Quiet Thread who was always in the room.',
        'published': '2025-12-11',
        'modified': '2026-12-19',
        'cover': ('cover.webp', 'An influencer filming in his bedroom while four glowing ghosts wait outside the window'),
        'og_alt': 'The four ghosts of the story with the influencer and The Quiet Thread',
        # (h2 prefix in the essay, kicker, display title, [(image, alt, caption kicker, caption)])
        'chapters': [
            ('Prologue', 'Prologue', 'The Story Before the Story', [
                ('prologue.webp', 'The influencer films at his ring light while a woman works in a lit window across the street', 'Prologue', 'You haven’t seen enough.')]),
            ('I. The Ghost of Origins', 'The first ghost', 'The Ghost of Origins', [
                ('origins.webp', 'The Ghost of Origins in a bronze velvet coat on a red clay road at night', 'I. The Ghost of Origins', 'Look at the soil before you judge the seed.'),
                ('origins-bus.webp', 'A young mother runs for a bus with her college books while her little girl watches', 'Origins', 'Some stories don’t begin with a lack of discipline.')]),
            ('II. The Ghost of Survival', 'The second ghost', 'The Ghost of Survival', [
                ('survival.webp', 'The Ghost of Survival in emerald velvet, snapping a peppermint stick', 'II. The Ghost of Survival', 'Watch what survival actually looks like.'),
                ('survival-snaps-1.webp', 'A young mother over a premature baby, then at the kitchen table with the bills', 'Survival', 'Snap.'),
                ('survival-snaps-2.webp', 'The same woman studying late at night, then graduating with her son beside her', 'Survival', 'Having less never meant understanding less.')]),
            ('III. The Ghost of Reflection', 'The third ghost', 'The Ghost of Reflection', [
                ('reflection.webp', 'The Ghost of Reflection in a mirrored gown, raising a coupe of amber aperitif', 'III. The Ghost of Reflection', 'See the truths you don’t want to name.'),
                ('reflection-mirror.webp', 'The influencer face to face with the Ghost of Reflection', 'Reflection', 'Not owning something is not the same as not understanding it.')]),
            ('IV. The Ghost of Consequence', 'The final ghost', 'The Ghost of Consequence', [
                ('consequence.webp', 'The faceless Ghost of Consequence, made of white light, holding a glowing ornament', 'IV. The Ghost of Consequence', 'Mindset cannot replace infrastructure.')]),
            ('Epilogue', 'Epilogue', 'What the Thread Reveals', [
                ('reveal.webp', 'The influencer alone at dawn, seeing the same woman on his bus, at his restaurant and across the street', 'The Reveal', 'You may not recognize us, but we have always been here.'),
                ('quiet-thread.webp', 'The Quiet Thread in a midnight-blue coat, seen from behind in a crowded dining room', 'The Quiet Thread', 'If you want to teach wealth, learn the histories of the people in the room with you.')]),
            ('AUTHOR', 'Author’s note', 'Author’s Note', [
                ('story-continues.webp', 'An open book and the four ghosts’ objects on a golden thread', 'The story continues', '')]),
        ],
    },
    'late-bloom': {
        'source': 'journal/late-bloom.html',
        'title': 'Late Bloom',
        'dek': 'A short story about what still blooms',
        'description': 'The illustrated edition of Late Bloom: Noa, a tired executive and single mom, a spring garden, '
                       'and a hummingbird that shows up right when she chooses herself.',
        'published': '2025-08-02',
        'modified': '2026-12-19',
        'cover': ('cover.webp', 'Noa kneels in her spring garden at dusk, looking up at a hummingbird by a blooming cherry tree'),
        'og_alt': 'Noa in her garden at dusk with a hummingbird and cherry blossoms',
        # Illustrations: prompts in OneDrive 09 - Creative Projects/Writing — The Cost of Care
        'chapters': [
            ('Opening Note', 'Before we begin', 'Opening Note', [
                ('opening.webp', 'Dried roses beside a single fresh pink tulip on a dining table at night', 'Opening note', 'What are you still holding on to?')]),
            ('Horizon', 'Chapter one', 'Horizon Doesn’t Rest', [
                ('horizon.webp', 'Noa steps off the elevator onto a glass executive floor, holding her tablet tight', 'I. Horizon Doesn’t Rest', 'Another day cleaning up someone else’s mess.'),
                ('conference.webp', 'Morning in a glass conference room: Gabriel at the head of the table on his phone, with Jenna, Camila and Noa', 'Posturing and Politics', 'There it is. The fake polite dagger.')]),
            ('If He Only Knew', 'Chapter two', 'If He Only Knew', [
                ('drive-memory.webp', 'Noa drives under cherry blossoms, lost in thought, while a faint memory hangs above her: an untouched dinner and Saint walking out the door', 'II. If He Only Knew', 'He’d slammed the door, leaving silence heavier than anger.'),
                # bodi faces the pickup page; saint (a memory, at home) comes last so her outfits stay in order
                ('bodi.webp', 'Bodi sings along in the passenger seat while Noa watches him, tender and bittersweet', 'Bodi', 'When the sun goes up, the moon comes down.', 1),
                ('saint.webp', 'Noa stands in her kitchen at night, arms folded, beside an untouched steak dinner and an empty chair', 'Saint', 'If he only knew.', 2)]),
            ('Serenity', 'Chapter three', 'Serenity Speaks', [
                ('serenity.webp', 'Split scene: Noa smiling on the phone in her kitchen, Serenity laughing in a cocktail lounge', 'III. Serenity Speaks', 'It’s called growing up, not giving up.')]),
            ('Silenced', 'Chapter four', 'Silenced Notifications', [
                ('bath.webp', 'Noa rests in a candlelit lavender bath while her phone buzzes face-down and Sage sleeps on the mat', 'IV. Silenced Notifications', 'Horizon never rests. I’ll call them back in the morning.')]),
            ('Morning', 'Chapter five', 'Morning Scramble', [
                ('morning.webp', 'Sage licks Noa awake in a sunlit bedroom, too late in the morning', 'V. Morning Scramble', 'Inhale. Exhale. Then she was off again.')]),
            ('Adonis', 'Chapter six', 'Adonis', [
                ('adonis.webp', 'In a sunny café, Adonis hands Noa her bag and their fingers brush', 'VI. Adonis', 'We should catch up properly sometime.')]),
            ('Garden', 'Chapter seven', 'Garden & Boundary', [
                ('garden.webp', 'In her garden at dusk, Noa holds her phone with soil on her hands, tulips beside her', 'VII. Garden & Boundary', 'You’re still here. So am I.'),
                ('mirror.webp', 'Noa, in her lavender jacket, smiles at her reflection in a hallway mirror, Sage at her feet', 'Late bloom', 'Maybe she was just a late bloom.')]),
            ('AUTHOR', 'Author’s note', 'Author’s Note', [
                ('continues.webp', 'An open book on garden soil with a dried rose, a fresh tulip, swim goggles, a car key and a hummingbird feather', 'The story continues', '')]),
        ],
    },
}

CHARS_PER_LINE = 58
LINES_PER_PAGE = 20


def body_html(src):
    s = (ROOT / src).read_text(encoding='utf-8')
    start = s.index('<div class="body">') + len('<div class="body">')
    end = s.index('<nav class="kp-next"', start)
    body = s[start:end]
    body = body[:body.rindex('</div>')]
    body = re.sub(r'<figure>.*?</figure>', '', body, flags=re.S)
    body = re.sub(r'<hr\s*/?>', '', body)
    return s, body


def chapters_of(body):
    parts = re.split(r'(<h2>.*?</h2>)', body, flags=re.S)
    out = []
    for j in range(1, len(parts), 2):
        head = html.unescape(re.sub(r'<[^>]+>', '', parts[j])).strip()
        blocks = re.findall(r'<blockquote\b.*?</blockquote>|<p\b.*?</p>|<h3\b.*?</h3>', parts[j + 1], flags=re.S)
        out.append((head, [b.strip() for b in blocks]))
    return out


def lines_of(block):
    text = re.sub(r'<br\s*/?>', '\n', block)
    text = html.unescape(re.sub(r'<[^>]+>', '', text))
    n = sum(max(1, math.ceil(len(seg.strip()) / CHARS_PER_LINE)) for seg in text.split('\n'))
    return n + 0.5 + (0.3 if block.startswith('<blockquote') else 0)


def paginate(blocks, first_cost):
    pages, cur, used = [], [], first_cost
    for b in blocks:
        cost = lines_of(b)
        if cur and used + cost > LINES_PER_PAGE:
            pages.append(cur); cur, used = [], 0
        cur.append(b); used += cost
    if cur: pages.append(cur)
    return pages


def pic(slug, img, alt, kicker, caption, chapter):
    cap = ''
    if caption or kicker:
        cap = (f'<figcaption><span class="kicker">{html.escape(kicker)}</span>{html.escape(caption)}</figcaption>')
    return (f'<figure class="fb-pg pic" data-chapter="{html.escape(chapter)}">'
            f'<img src="/media/stories/{slug}/{img}" alt="{html.escape(alt)}" width="1080" height="1350" loading="lazy" decoding="async" />'
            f'{cap}</figure>')


def build(slug):
    st = STORIES[slug]
    src, body = body_html(st['source'])
    found = chapters_of(body)
    pages = []
    cimg, calt = st['cover']
    pages.append(f'<figure class="fb-pg pic cover" data-chapter="Cover">'
                 f'<img src="/media/stories/{slug}/{cimg}" alt="{html.escape(calt)}" width="1080" height="1350" decoding="async" fetchpriority="high" />'
                 f'<div class="cover-title"><h2>{html.escape(st["title"]).replace("-", "\u2011")}</h2><p>{html.escape(st["dek"])}</p>'
                 f'<span class="by">A Katoya Palmer story</span></div></figure>')
    words = 0
    for prefix, kicker, title, imgs in st['chapters']:
        match = [c for c in found if c[0].upper().startswith(prefix.upper())]
        if not match:
            sys.exit(f'chapter not found in essay: {prefix}')
        _, blocks = match[0]
        words += sum(len(html.unescape(re.sub(r'<[^>]+>', ' ', b)).split()) for b in blocks)
        tpages = paginate(blocks, 4)
        texts = []
        for k, blks in enumerate(tpages):
            head = (f'<h2><span class="kicker">{html.escape(kicker)}</span>{html.escape(title)}</h2>' if k == 0 else '')
            texts.append(f'<section class="fb-pg text" data-chapter="{html.escape(title)}">{head}'
                         + ''.join(blks) + '</section>')
        # an image tuple may end with the index of the text page it should sit before (to face it)
        placed = {im[4]: pic(slug, *im[:4], chapter=title) for im in imgs[1:] if len(im) > 4}
        pics = [pic(slug, *im[:4], chapter=title) for im in imgs if len(im) == 4 or im is imgs[0]]
        if placed:
            seq = [pics[0]]
            for k, t in enumerate(texts):
                if k in placed: seq.append(placed.pop(k))
                seq.append(t)
            seq.extend(placed.values())
            pages.extend(seq)
            continue
        # first picture opens the chapter, the rest are spread evenly through its text
        seq = [pics[0]]
        rest = pics[1:]
        gap = max(1, math.ceil(len(texts) / (len(rest) + 1)))
        for k, t in enumerate(texts):
            seq.append(t)
            if rest and (k + 1) % gap == 0 and k + 1 < len(texts):
                seq.append(rest.pop(0))
        seq.extend(rest)
        pages.extend(seq)

    # the page skeleton borrows the head, header and footer of the source essay page
    csp = re.search(r'<meta http-equiv="Content-Security-Policy"[^>]*>', src).group(0)
    header = src[src.index('<!-- kp-header:start'):src.index('<!-- kp-header:end -->') + len('<!-- kp-header:end -->')]
    footer = src[src.index('<footer class="kp-foot">'):src.index('</footer>') + len('</footer>')]
    url = f'{SITE}/stories/{slug}/'
    essay_url = f'/{st["source"]}'
    minutes = math.ceil(words / 230)
    ld = {"@context": "https://schema.org", "@type": "ShortStory", "name": st['title'], "headline": st['title'],
          "description": st['description'], "url": url, "image": f'{SITE}/media/stories/{slug}/og.jpg',
          "datePublished": st['published'], "dateModified": st['modified'], "inLanguage": "en",
          "author": {"@type": "Person", "name": "Katoya Raquell Palmer", "url": f'{SITE}/'}}
    t = html.escape(st['title']); d = html.escape(st['description'])
    out = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
{csp}
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{t}: the illustrated story | Katoya Palmer</title>
<meta name="description" content="{d}" />
<meta name="author" content="Katoya Raquell Palmer" />
<meta name="robots" content="index, follow" />
<link rel="canonical" href="{url}" />
<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg" />
<meta property="og:type" content="article" />
<meta property="og:site_name" content="Katoya Palmer" />
<meta property="og:title" content="{t}: the illustrated story" />
<meta property="og:description" content="{d}" />
<meta property="og:url" content="{url}" />
<meta property="og:image" content="{SITE}/media/stories/{slug}/og.jpg" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta property="og:image:alt" content="{html.escape(st.get('og_alt', st['cover'][1]))}" />
<meta property="article:published_time" content="{st['published']}" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{t}: the illustrated story" />
<meta name="twitter:description" content="{d}" />
<meta name="twitter:image" content="{SITE}/media/stories/{slug}/og.jpg" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Jost:wght@400;500;600;700&family=Syne:wght@600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet" />
<script src="/tb-events.js" defer></script>
<link rel="apple-touch-icon" href="/apple-touch-icon.png" />
<link rel="stylesheet" href="/assets/site.css" />
<script src="/assets/consent.js" defer></script>
<link rel="stylesheet" href="/assets/kp-music.css" />
<script src="/assets/kp-music.js" defer></script>
<link rel="stylesheet" href="/assets/flipbook.css" />
<script src="/assets/flipbook.js" defer></script>
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False)}
</script>
<link rel="stylesheet" href="/assets/kp-header.css" />
<script src="/assets/kp-header.js" defer></script>
</head>
<body class="fb-page" data-screen-label="Illustrated story" data-track="journal">
<a class="skip-link" href="#main">Skip to content</a>
{header}
<span id="main"></span>

<header class="fb-intro">
  <div class="lane">A Katoya Palmer story · Illustrated edition</div>
  <h1>{t}</h1>
  <p>{html.escape(st['dek'])} · {minutes} min read</p>
</header>

<main class="fb-stage" aria-label="{t}, illustrated story">
  <div class="fb-book">
    {(chr(10) + '    ').join(pages)}
  </div>
  <div class="fb-ctrl" aria-label="Turn pages">
    <button class="prev" type="button" aria-label="Previous page">&larr;</button>
    <span class="where" aria-live="polite"></span>
    <button class="next" type="button" aria-label="Next page">&rarr;</button>
  </div>
  <p class="fb-hint">Use the arrows, your keyboard, or swipe to turn the page</p>
</main>

<aside class="fb-after">
  <p>Prefer to read it straight through? <a href="{essay_url}">Read the text-only version</a>.</p>
  <p>New stories and essays arrive in Thought, Taste &amp; Presence, my weekly letter.<br />
  <a class="btn" href="https://ee4a3130.sibforms.com/serve/MUIFAJP_UHMcBS1cYVw5mV8I2naK8-vwkEEE59UVm6uTXaad3tf3vL9gwFDGqBjdG3KJQFKt3m9pgqFKrB9c6BSLfleUNrvqHk6ftbmCrerxDy0bgt46GHSCX9SKk4HpdpGfrsWmKnIBry2UQy93cUrYwUaEEaoFAKsyJiPlKQdtBDx24kzfmJcNsCjHf3lNED_s_msGzm7nP1Zq2Q==?utm_source=site&amp;utm_medium=story&amp;utm_campaign=ttp_weekly&amp;utm_content={slug}">Get my weekly letter</a></p>
</aside>

{footer}

</body>
</html>
'''
    dest = ROOT / 'stories' / slug / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(out, encoding='utf-8', newline='')
    print(f'wrote {dest.relative_to(ROOT)}: {len(pages)} pages, {words} words')


if __name__ == '__main__':
    for slug in (sys.argv[1:] or list(STORIES)):
        build(slug)
