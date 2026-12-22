"""Everything the README says, in Spanish, Catalan and English.

Facts come from the portfolio (src/data/portfolioContent.jsx and
portfolioProjects.jsx); keep them in step when either changes.
"""
from __future__ import annotations

PORTFOLIO = 'https://marcmunta.github.io/Portfolio/'
LINKEDIN = 'https://www.linkedin.com/in/marc-muntan%C3%A9-clar%C3%A0-ab6a0a276/'
EMAIL = 'marcmclara@gmail.com'
LINKS = {
    'rutia': ('https://marcmunta.github.io/Proyecto-1/', 'https://github.com/MarcMunta/Proyecto-1'),
    'cpd': ('https://marcmunta.github.io/Proyecto-3/', 'https://github.com/MarcMunta/Proyecto-3'),
    'klime': ('https://marcmunta.github.io/Klime/', None),
}

LANGS = {
    'es': {
        'file': 'README.md',
        'hero': {
            'alt': 'Marc Muntané Clarà, producto, datos e IA: autorretrato impreso en caracteres ASCII, en dos tintas.',
            'status': 'Disponible para oportunidades junior',
            'name': ['Marc Muntané', 'Clarà'],
            'role': 'Producto, datos e IA',
            'thesis': ['Construyo software que se puede abrir', 'y probar: interfaz, datos y modelo,', 'de punta a punta.'],
            'narrow': ['Construyo software que se puede', 'abrir y probar: interfaz, datos', 'y modelo, de punta a punta.'],
            'go': 'Ver portfolio',
        },
        'nav': ('<b>ES</b>', '<a href="./README.ca.md">CA</a>', '<a href="./README.en.md">EN</a>'),
        'intro': 'Construyo software que se puede abrir y probar. Curso el Máster en IA y Big Data en STUCOM, después de DAM y DAW. Todo lo de abajo tiene una demo publicada, y las figuras son las mismas escenas 3D que en mi [portfolio]({portfolio}), impresas como texto en dos tintas.',
        'h_work': 'Trabajo seleccionado',
        'demo': 'Abrir demo →', 'code': 'Ver código', 'team': 'en equipo',
        'projects': {
            'rutia': ('Rutia', 'Máster IA & Big Data · proyecto 1',
                      'Planificador de reparto en frío para una distribuidora de comida perecedera. Convierte su base de datos en un plan de producción, rutas por carretera y el seguimiento de cada camión hasta la entrega.',
                      ['**133 pedidos en 46 rutas** con 10 camiones: **59,4 % menos coste** que un viaje por pedido y 82 t menos de CO₂.',
                       'Ahorros de Clarke-Wright y búsqueda local con frescura mínima, carreteras reales (OSRM) y normas de conducción CE 561/2006.',
                       'Comparado con otros 5 métodos en 30 escenarios: gana en 29.'],
                      'Python · FastAPI · DuckDB · React · TypeScript',
                      'fig. 1 · Las 46 rutas de Rutia, por turnos, sobre un relieve ilustrativo de España. Todas salen de la base de Mataró.'),
            'cpd': ('¿Dónde construir un CPD?', 'Máster IA & Big Data · proyecto 3',
                    'Sistema de apoyo a la decisión que evalúa dónde instalar un centro de datos en España: viabilidad, rentabilidad y motivos por provincia, con el precio de la luz y el tiempo en directo.',
                    ['**52 provincias** simuladas con datos reales: clima, precio de la luz, agua, red eléctrica y latencia, hasta VAN, ROI y recuperación.',
                     'Cuatro tipos de CPD, de Edge (5 MW) a campus de IA (300 MW); el mapa, la lista y la ficha cambian con cada uno.',
                     'Capas Bronze, Silver y Gold en DuckDB; REData y Open-Meteo en vivo.'],
                    'Python · DuckDB · React · TypeScript · MapLibre',
                    'fig. 2 · Los 28 municipios que puntúa el mapa CPD. La altura es la puntuación; en color, los 12 viables.'),
            'klime': ('Klime', 'Prototipo publicado',
                      'Storefront editorial para una marca de básicos urbanos, construido como producto usable y preparado para evolucionar a comercio real.',
                      ['Catálogo de **10 prendas** con variantes, talla, favoritos, cesta y checkout demo persistentes.',
                       'ES, CA y EN; tema claro y oscuro, cuenta Supabase preparada y comunidad de producto.',
                       'Publicado en GitHub Pages con typecheck, build y flujo responsive validados.'],
                      'React · TypeScript · Supabase',
                      'fig. 3 · Una sudadera del catálogo de Klime, dibujada como un estudio de pliegues.'),
        },
        'data': {'rutia': [('46', 'rutas'), ('10', 'camiones'), ('−59,4 %', 'coste')],
                 'cpd': [('52', 'provincias'), ('4', 'tipos de CPD'), ('5–300', 'MW')],
                 'klime': [('10', 'prendas'), ('3', 'idiomas'), ('2', 'temas')]},
        'ask': ['¿Construimos', 'algo útil?'], 'go': 'Hablemos',
        'h_edu': 'Formación',
        'edu': [('2026 ─ 2027', 'Máster en IA & Big Data', 'STUCOM, Barcelona'),
                ('2025 ─ 2026', 'Desarrollo de Aplicaciones Multiplataforma (DAM)', 'STUCOM'),
                ('2023 ─ 2025', 'Desarrollo de Aplicaciones Web (DAW)', 'STUCOM'),
                ('2021 ─ 2023', 'Sistemas Microinformáticos y Redes (SMX)', 'STUCOM')],
        'h_exp': 'Experiencia',
        'exp': [('2025 ─ 2026', 'M5 Studio · Erasmus+ y prácticas', 'Flutter y UX · 850 h'),
                ('2024 ─ 2025', 'Viascooter · prácticas DAW', 'web e IT · 350 h'),
                ('2023 ─ 2024', 'Marc Bartra · entrenador', 'niños de 3 a 5 años'),
                ('2022 ─ 2024', 'Cales de Pachs · producción', 'secado de cal · 800 h'),
                ('2022 ─ 2023', 'Gestinet · prácticas SMX', 'soporte y redes · 350 h'),
                ('2021 ─ 2022', 'Consell Esportiu · árbitro', 'primaria · 100 h')],
        'h_stack': 'Con qué trabajo',
        'stack': [('producto', 'React · Next.js · TypeScript · accesibilidad · diseño de interacción'),
                  ('datos', 'Python · pandas · DuckDB · previsión · optimización'),
                  ('backend', 'Java · Spring Boot · FastAPI · SQL · testing'),
                  ('móvil', 'Kotlin · Flutter'),
                  ('idiomas', 'castellano · català · english')],
        'h_contact': 'Hablemos',
        'contact_line': '¿Encaja mi forma de trabajar con tu equipo? Escríbeme y te respondo con contexto.',
        'cv': 'CV',
        'sig_caption': 'fig. 4 · La firma: la ruta MM, del primer punto al último.',
        'footer': 'Este README se genera con <code>tools/ascii/build.py</code> a partir de mi foto y de las figuras 3D del portfolio. Cada figura es texto: los 95 caracteres ASCII de JetBrains Mono, en dos tintas.',
    },
    'ca': {
        'file': 'README.ca.md',
        'hero': {
            'alt': 'Marc Muntané Clarà, producte, dades i IA: autoretrat imprès en caràcters ASCII, en dues tintes.',
            'status': 'Disponible per a oportunitats junior',
            'name': ['Marc Muntané', 'Clarà'],
            'role': 'Producte, dades i IA',
            'thesis': ['Construeixo software que es pot obrir', 'i provar: interfície, dades i model,', 'de punta a punta.'],
            'narrow': ['Construeixo software que es pot', 'obrir i provar: interfície, dades', 'i model, de punta a punta.'],
            'go': 'Veure portfolio',
        },
        'nav': ('<a href="./README.md">ES</a>', '<b>CA</b>', '<a href="./README.en.md">EN</a>'),
        'intro': 'Construeixo software que es pot obrir i provar. Curso el Màster en IA i Big Data a STUCOM, després de DAM i DAW. Tot el que hi ha a sota té una demo publicada, i les figures són les mateixes escenes 3D que al meu [portfolio]({portfolio}), impreses com a text en dues tintes.',
        'h_work': 'Treball seleccionat',
        'demo': 'Obrir demo →', 'code': 'Veure codi', 'team': 'en equip',
        'projects': {
            'rutia': ('Rutia', 'Màster IA & Big Data · projecte 1',
                      'Planificador de repartiment en fred per a una distribuïdora de menjar perible. Converteix la seva base de dades en un pla de producció, rutes per carretera i el seguiment de cada camió fins a l’entrega.',
                      ['**133 comandes en 46 rutes** amb 10 camions: **un 59,4 % menys de cost** que un viatge per comanda i 82 t menys de CO₂.',
                       'Estalvis de Clarke-Wright i cerca local amb frescor mínima, carreteres reals (OSRM) i normes de conducció CE 561/2006.',
                       'Comparat amb 5 mètodes més en 30 escenaris: guanya en 29.'],
                      'Python · FastAPI · DuckDB · React · TypeScript',
                      'fig. 1 · Les 46 rutes de Rutia, per torns, sobre un relleu il·lustratiu d’Espanya. Totes surten de la base de Mataró.'),
            'cpd': ('On construir un CPD?', 'Màster IA & Big Data · projecte 3',
                    'Sistema de suport a la decisió que avalua on instal·lar un centre de dades a Espanya: viabilitat, rendibilitat i motius per província, amb el preu de la llum i el temps en directe.',
                    ['**52 províncies** simulades amb dades reals: clima, preu de la llum, aigua, xarxa elèctrica i latència, fins al VAN, el ROI i la recuperació.',
                     'Quatre tipus de CPD, d’Edge (5 MW) a campus d’IA (300 MW); el mapa, la llista i la fitxa canvien amb cadascun.',
                     'Capes Bronze, Silver i Gold a DuckDB; REData i Open-Meteo en viu.'],
                    'Python · DuckDB · React · TypeScript · MapLibre',
                    'fig. 2 · Els 28 municipis que puntua el mapa CPD. L’alçada és la puntuació; en color, els 12 viables.'),
            'klime': ('Klime', 'Prototip publicat',
                      'Storefront editorial per a una marca de bàsics urbans, construït com un producte usable i preparat per evolucionar a comerç real.',
                      ['Catàleg de **10 peces** amb variants, talla, favorits, cistella i checkout demo persistents.',
                       'ES, CA i EN; tema clar i fosc, compte Supabase preparat i comunitat de producte.',
                       'Publicat a GitHub Pages amb typecheck, build i flux responsive validats.'],
                      'React · TypeScript · Supabase',
                      'fig. 3 · Una dessuadora del catàleg de Klime, dibuixada com un estudi de plecs.'),
        },
        'data': {'rutia': [('46', 'rutes'), ('10', 'camions'), ('−59,4 %', 'cost')],
                 'cpd': [('52', 'províncies'), ('4', 'tipus de CPD'), ('5–300', 'MW')],
                 'klime': [('10', 'peces'), ('3', 'idiomes'), ('2', 'temes')]},
        'ask': ['Construïm', 'alguna cosa', 'útil?'], 'go': 'Parlem',
        'h_edu': 'Formació',
        'edu': [('2026 ─ 2027', 'Màster en IA & Big Data', 'STUCOM, Barcelona'),
                ('2025 ─ 2026', 'Desenvolupament d’Aplicacions Multiplataforma (DAM)', 'STUCOM'),
                ('2023 ─ 2025', 'Desenvolupament d’Aplicacions Web (DAW)', 'STUCOM'),
                ('2021 ─ 2023', 'Sistemes Microinformàtics i Xarxes (SMX)', 'STUCOM')],
        'h_exp': 'Experiència',
        'exp': [('2025 ─ 2026', 'M5 Studio · Erasmus+ i pràctiques', 'Flutter i UX · 850 h'),
                ('2024 ─ 2025', 'Viascooter · pràctiques DAW', 'web i IT · 350 h'),
                ('2023 ─ 2024', 'Marc Bartra · entrenador', 'infants de 3 a 5 anys'),
                ('2022 ─ 2024', 'Cales de Pachs · producció', 'assecatge de calç · 800 h'),
                ('2022 ─ 2023', 'Gestinet · pràctiques SMX', 'suport i xarxes · 350 h'),
                ('2021 ─ 2022', 'Consell Esportiu · àrbitre', 'primària · 100 h')],
        'h_stack': 'Amb què treballo',
        'stack': [('producte', 'React · Next.js · TypeScript · accessibilitat · disseny d’interacció'),
                  ('dades', 'Python · pandas · DuckDB · previsió · optimització'),
                  ('backend', 'Java · Spring Boot · FastAPI · SQL · testing'),
                  ('mòbil', 'Kotlin · Flutter'),
                  ('idiomes', 'castellano · català · english')],
        'h_contact': 'Parlem',
        'contact_line': 'Encaixa la meva manera de treballar amb el teu equip? Escriu-me i et respondré amb context.',
        'cv': 'CV',
        'sig_caption': 'fig. 4 · La signatura: la ruta MM, del primer punt a l’últim.',
        'footer': 'Aquest README es genera amb <code>tools/ascii/build.py</code> a partir de la meva foto i de les figures 3D del portfolio. Cada figura és text: els 95 caràcters ASCII de JetBrains Mono, en dues tintes.',
    },
    'en': {
        'file': 'README.en.md',
        'hero': {
            'alt': 'Marc Muntané Clarà, product, data, and AI: a self-portrait printed in ASCII characters, in two inks.',
            'status': 'Open to junior opportunities',
            'name': ['Marc Muntané', 'Clarà'],
            'role': 'Product, data, and AI',
            'thesis': ['I build software you can open and try:', 'interface, data, and model,', 'end to end.'],
            'narrow': ['I build software you can open', 'and try: interface, data, and', 'model, end to end.'],
            'go': 'View portfolio',
        },
        'nav': ('<a href="./README.md">ES</a>', '<a href="./README.ca.md">CA</a>', '<b>EN</b>'),
        'intro': "I build software you can open and try. I'm studying the AI & Big Data Master's at STUCOM, after DAM and DAW (cross-platform and web application development). Everything below has a published demo, and the figures are the same 3D scenes as in my [portfolio]({portfolio}), printed as text in two inks.",
        'h_work': 'Selected work',
        'demo': 'Open demo →', 'code': 'View code', 'team': 'team project',
        'projects': {
            'rutia': ('Rutia', "AI & Big Data Master's · project 1",
                      'A cold-chain delivery planner for a perishable-food distributor. It turns the company database into a production schedule, road routes, and the follow-up of every truck until delivery.',
                      ['**133 orders in 46 routes** with 10 trucks: **59.4% lower cost** than one trip per order and 82 t less CO₂.',
                       'Clarke-Wright savings and local search with minimum freshness, real roads (OSRM), and EU driving rules 561/2006.',
                       'Benchmarked against 5 other methods in 30 scenarios: wins 29.'],
                      'Python · FastAPI · DuckDB · React · TypeScript',
                      'fig. 1 · Rutia’s 46 routes, in turns, over an illustrative relief of Spain. They all leave the Mataró depot.'),
            'cpd': ('Where to build a data centre?', "AI & Big Data Master's · project 3",
                    'A decision-support system that evaluates where to build a data centre in Spain: feasibility, profitability, and reasons per province, with live electricity prices and weather.',
                    ['**52 provinces** simulated with real data: climate, electricity price, water, grid, and latency, through to NPV, ROI, and payback.',
                     'Four data-centre types, from Edge (5 MW) to an AI campus (300 MW); the map, list, and detail all switch with each one.',
                     'Bronze, Silver, and Gold layers in DuckDB; live REData and Open-Meteo.'],
                    'Python · DuckDB · React · TypeScript · MapLibre',
                    'fig. 2 · The 28 municipalities scored by the data-centre map. Height is the score; in colour, the 12 viable ones.'),
            'klime': ('Klime', 'Published prototype',
                      'An editorial storefront for an urban essentials brand, built as a usable product and ready to evolve into real commerce.',
                      ['**10-product catalogue** with variants, sizing, favourites, cart, and persistent demo checkout.',
                       'ES, CA, and EN; light and dark theme, Supabase account foundation, and product community.',
                       'Published on GitHub Pages with typecheck, build, and responsive flow validation.'],
                      'React · TypeScript · Supabase',
                      'fig. 3 · A hoodie from the Klime catalogue, drawn as a study of folds.'),
        },
        'data': {'rutia': [('46', 'routes'), ('10', 'trucks'), ('−59.4%', 'cost')],
                 'cpd': [('52', 'provinces'), ('4', 'data-centre types'), ('5–300', 'MW')],
                 'klime': [('10', 'garments'), ('3', 'languages'), ('2', 'themes')]},
        'ask': ['Shall we build', 'something', 'useful?'], 'go': 'Get in touch',
        'h_edu': 'Education',
        'edu': [('2026 ─ 2027', "Master's in AI & Big Data", 'STUCOM, Barcelona'),
                ('2025 ─ 2026', 'Cross-platform Application Development (DAM)', 'STUCOM'),
                ('2023 ─ 2025', 'Web Application Development (DAW)', 'STUCOM'),
                ('2021 ─ 2023', 'Microcomputer Systems and Networks (SMX)', 'STUCOM')],
        'h_exp': 'Experience',
        'exp': [('2025 ─ 2026', 'M5 Studio · Erasmus+ placement', 'Flutter and UX · 850 h'),
                ('2024 ─ 2025', 'Viascooter · DAW internship', 'web and IT · 350 h'),
                ('2023 ─ 2024', 'Marc Bartra · coach', 'children aged 3 to 5'),
                ('2022 ─ 2024', 'Cales de Pachs · production', 'lime drying · 800 h'),
                ('2022 ─ 2023', 'Gestinet · SMX internship', 'support and networks · 350 h'),
                ('2021 ─ 2022', 'Consell Esportiu · referee', 'primary school · 100 h')],
        'h_stack': 'What I work with',
        'stack': [('product', 'React · Next.js · TypeScript · accessibility · interaction design'),
                  ('data', 'Python · pandas · DuckDB · forecasting · optimisation'),
                  ('backend', 'Java · Spring Boot · FastAPI · SQL · testing'),
                  ('mobile', 'Kotlin · Flutter'),
                  ('languages', 'castellano · català · english')],
        'h_contact': "Let's talk",
        'contact_line': 'Does the way I work fit your team? Write to me and I will reply with context.',
        'cv': 'CV',
        'sig_caption': 'fig. 4 · The signature: the MM route, from the first point to the last.',
        'footer': 'This README is generated by <code>tools/ascii/build.py</code> from my photo and the portfolio’s 3D figures. Every figure is text: the 95 ASCII characters of JetBrains Mono, in two inks.',
    },
}

ALTS = {
    'es': {'rutia': 'Mapa de España en relieve, impreso en ASCII, con las rutas de Rutia en color: {data}.',
           'cpd': 'Mapa de España impreso en ASCII con una torre por municipio puntuado: {data}.',
           'klime': 'Sudadera de Klime impresa en ASCII: {data}.',
           'contact': '{ask} Las letras MM en volumen, impresas en ASCII.'},
    'ca': {'rutia': 'Mapa d’Espanya en relleu, imprès en ASCII, amb les rutes de Rutia en color: {data}.',
           'cpd': 'Mapa d’Espanya imprès en ASCII amb una torre per municipi puntuat: {data}.',
           'klime': 'Dessuadora de Klime impresa en ASCII: {data}.',
           'contact': '{ask} Les lletres MM en volum, impreses en ASCII.'},
    'en': {'rutia': 'Relief map of Spain printed in ASCII, with Rutia’s routes in colour: {data}.',
           'cpd': 'Map of Spain printed in ASCII, with a tower for every scored municipality: {data}.',
           'klime': 'A Klime hoodie printed in ASCII: {data}.',
           'contact': '{ask} The letters MM as solids, printed in ASCII.'},
}


def alt(lang: str, key: str) -> str:
    t = LANGS[lang]
    if key == 'hero':
        return t['hero']['alt']
    data = ', '.join(f'{value} {label}' for value, label in t['data'].get(key, []))
    return ALTS[lang][key].format(data=data, ask=' '.join(t['ask']))


def poster(lang: str, key: str, link: str) -> str:
    """A linked poster: tall on phones and, where the paper is a light one,
    on its dark version when the reader's theme is dark."""
    name = f'assets/ascii/{key}-{lang}'
    dark, phone = '(prefers-color-scheme: dark)', '(max-width: 600px)'
    sources = [(phone, '-tall')]
    if key in ('cpd', 'klime'):
        sources = [(f'{phone} and {dark}', '-tall-dark'), (phone, '-tall'), (dark, '-dark')]
    # Inside a <p> the whole of it is one HTML block. Without it, Markdown ends
    # the paragraph at <source> and GitHub is left with an empty <picture>.
    return (f'<p><a href="{link}"><picture>\n'
            + ''.join(f'  <source media="{media}" srcset="{name}{end}.svg">\n' for media, end in sources)
            + f'  <img alt="{alt(lang, key)}" src="{name}.svg" width="100%">\n</picture></a></p>')


def timeline(items) -> str:
    width = max(len(what) for _, what, _ in items) + 3
    return '\n'.join(f'{when}   {what} {"·" * (width - len(what))} {where}' for when, what, where in items)


def readme(lang: str) -> str:
    t = LANGS[lang]
    out = [
        '<!-- Generated by tools/ascii/build.py; edit tools/ascii/content.py instead. -->',
        '',
        poster(lang, 'hero', PORTFOLIO),
        '',
        '<p align="center">' + ' · '.join(t['nav']) + f' · <a href="{PORTFOLIO}">Portfolio</a></p>',
        '',
        t['intro'].format(portfolio=PORTFOLIO),
        '',
        f'## {t["h_work"]}',
        '',
    ]
    for key in ('rutia', 'cpd', 'klime'):
        title, status, summary, facts, stack, caption = t['projects'][key]
        demo, code = LINKS[key]
        tag = f'{status} · {t["team"]}' if key != 'klime' else status
        links = f'**[{t["demo"]}]({demo})**' + (f' · [{t["code"]}]({code})' if code else '')
        out += [
            f'### {title}',
            '',
            poster(lang, key, demo),
            '',
            f'<sub>{caption}</sub>',
            '',
            f'**{tag}.** {summary}',
            '',
            *[f'- {fact}' for fact in facts],
            f'- {stack}',
            '',
            links,
            '',
        ]
    out += [
        f'## {t["h_edu"]}', '', '```text', timeline(t['edu']), '```', '',
        f'## {t["h_exp"]}', '', '```text', timeline(t['exp']), '```', '',
        f'## {t["h_stack"]}', '', '```text',
        '\n'.join(f'{label:<11}{value}' for label, value in t['stack']), '```', '',
        f'## {t["h_contact"]}', '',
        poster(lang, 'contact', f'{PORTFOLIO}#contact'), '',
        f'<sub>{t["sig_caption"]}</sub>', '',
        t['contact_line'], '',
        f'**[{EMAIL}](mailto:{EMAIL})** · [LinkedIn]({LINKEDIN}) · [Portfolio]({PORTFOLIO}) · [{t["cv"]}]({PORTFOLIO}#cv)',
        '',
        f'<p align="center"><sub>{t["footer"]}</sub></p>',
        '',
    ]
    return '\n'.join(out)
