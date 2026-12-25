"""Writes README.md, README.ca.md and README.en.md.

    python tools/film/build.py

The words live in content.py. The films in assets/film come from record.mjs and
encode.py, and only have to be made again when the portfolio's scenes change:

    node record.mjs --portfolio <portfolio> --out <frames>
    python encode.py --frames <frames>
"""
from __future__ import annotations

from pathlib import Path

from content import EMAIL, FILES, LANGS, LINKEDIN, LINKS, PORTFOLIO

REPO = Path(__file__).resolve().parent.parent.parent
PHONE, DARK, STILL = '(max-width: 600px)', '(prefers-color-scheme: dark)', '(prefers-reduced-motion: reduce)'


def film(lang: str, key: str, link: str) -> str:
    """A linked film: square on phones, in the reader's theme, and standing
    still for whoever asks for less motion."""
    sources = []
    for still in (True, False):
        for phone in (True, False):
            for dark in (True, False):
                asked = [query for query, on in ((STILL, still), (PHONE, phone), (DARK, dark)) if on]
                if not asked:
                    continue
                name = f'{key}-{"dark" if dark else "light"}-{"tall" if phone else "wide"}{"-still" if still else ""}'
                sources.append(f'  <source media="{" and ".join(asked)}" srcset="assets/film/{name}.webp">\n')
    # Inside a <p> the whole of it is one HTML block. Without it, Markdown ends
    # the paragraph at <source> and GitHub is left with an empty <picture>.
    return (f'<p><a href="{link}"><picture>\n{"".join(sources)}'
            f'  <img alt="{LANGS[lang]["alt"][key]}" src="assets/film/{key}-light-wide.webp" width="100%">\n</picture></a></p>')


def entries(items) -> str:
    return '\n'.join(f'- **{what}**<br>{when}' for what, when in items)


def readme(lang: str) -> str:
    t = LANGS[lang]
    languages = ' · '.join(f'<b>{code.upper()}</b>' if code == lang else f'<a href="./{name}">{code.upper()}</a>' for code, name in FILES.items())
    out = [
        '<!-- Written by tools/film/build.py; edit tools/film/content.py instead. -->',
        film(lang, 'hero', PORTFOLIO),
        f'<p align="center">{languages} · <a href="{PORTFOLIO}">Portfolio</a> · <a href="{LINKEDIN}">LinkedIn</a></p>',
        f'# {t["claim"]}',
        f'{t["intro"]} **{t["status"]}**',
        '\n'.join(f'- **{name}.** {text}' for name, text in t['acts']),
    ]
    for key, (title, kind, summary, facts, caption) in t['projects'].items():
        demo, code = LINKS[key]
        out += [
            f'## {title}',
            film(lang, key, demo),
            f'<sub>{caption}</sub>',
            f'**{kind}.** {summary}',
            '\n'.join(f'- {fact}' for fact in facts),
            f'**[{t["demo"]} →]({demo})**' + (f' · [{t["code"]}]({code})' if code else ''),
        ]
    out += [
        f'## {t["h_path"]}',
        f'### {t["h_edu"]}', entries(t['edu']),
        f'### {t["h_exp"]}', entries(t['exp']),
        f'### {t["h_stack"]}', '\n'.join(f'- **{name}:** {tools}' for name, tools in t['stack']),
        f'## {t["ask"]}',
        film(lang, 'arch', f'{PORTFOLIO}#contact'),
        t['contact'],
        f'**[{EMAIL}](mailto:{EMAIL})**',
        f'[LinkedIn]({LINKEDIN}) · [Portfolio]({PORTFOLIO}) · [{t["cv"]}]({PORTFOLIO}#cv)',
        f'<p align="center"><sub>{t["footer"]}</sub></p>',
    ]
    return '\n\n'.join(out) + '\n'


if __name__ == '__main__':
    for code, name in FILES.items():
        (REPO / name).write_text(readme(code), encoding='utf-8', newline='\n')
        print(name)
