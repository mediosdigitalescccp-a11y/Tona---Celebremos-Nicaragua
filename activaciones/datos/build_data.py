"""Genera datos.js desde el volcado de la hoja "Data Toña 2026 - Activaciones" (Data_Activaciones_FB_Ads!A1:BO)."""
import json, sys, re, collections
raw = json.load(open(sys.argv[1]))['values']
out = sys.argv[2]
f = lambda x: float(x) if x not in (None, '') else 0.0
G = lambda r, i: r[i] if len(r) > i else ''
GRUPO = [('boost', r'BOOST_CONTENIDO'), ('astro', r'ASTRO'), ('cerveza', r'CERVEZA'), ('sabor', r'SABOR'), ('conciertos', r'OZUNA|CONCIERTO')]
def grupo(c):
    for g, p in GRUPO:
        if re.search(p, c): return g
    return 'otros'
MESN = {'MAY': 'mayo', 'AGO': 'agosto', 'SEPTIEMBRE': 'septiembre', 'OCT': 'octubre', 'NOV': 'noviembre'}
def corto(c):
    if 'BOOST_CONTENIDO' in c:
        m = re.search(r'CONTENIDO_(MAY|AGO|SEPTIEMBRE|OCT|NOV)', c); return 'Boost de contenido · ' + MESN[m.group(1)].capitalize()
    if 'BOOST_ASTRO' in c: return 'Astro Awards · Boost'
    if 'ASTRO' in c: return 'Astro Awards · Premio'
    if 'CERVEZA' in c: return 'Día de la Cerveza'
    if 'SABOR' in c:
        m = re.search(r'SABOR_([A-ZÁÉÍÓÚÑ]+)', c); return 'Toña Sabor · ' + m.group(1).capitalize()
    if 'OZUNA' in c: return 'Concierto Ozuna'
    return c
OBJ = lambda c: 'Alcance' if '_RCH_' in c else 'Interacción' if '_ENG_' in c else 'Always On' if '_AON_' in c else '—'
diario, cre, aud = [], collections.OrderedDict(), {}
for r in raw[1:]:
    if G(r, 1) and G(r, 2):
        c = r[2]
        diario.append({'fecha': r[1], 'campana': c, 'grupo': grupo(c), 'alcance': f(G(r, 3)), 'impresiones': f(G(r, 4)), 'interacciones': f(G(r, 5)), 'clics': f(G(r, 7)), 'comentarios': f(G(r, 8)), 'costo': f(G(r, 10)), 'reproducciones': f(G(r, 11)), 'reacciones': f(G(r, 12)), 'thruplay': f(G(r, 13))})
    if G(r, 16) and G(r, 17):
        k = (r[17], r[18]); o = cre.setdefault(k, {'campana': r[17], 'anuncio': r[18], 'url': '', 'impresiones': 0, 'interacciones': 0, 'comentarios': 0, 'desde': r[16], 'hasta': r[16]})
        if G(r, 19) and (not o['url'] or r[16] >= o['hasta']): o['url'] = r[19]
        o['impresiones'] += f(G(r, 21)); o['interacciones'] += f(G(r, 22)); o['comentarios'] += f(G(r, 24))
        o['desde'] = min(o['desde'], r[16]); o['hasta'] = max(o['hasta'], r[16])
    for dim, i in (('genero', 27), ('edad', 34), ('region', 41)):
        if G(r, i) and G(r, i + 1):
            k = re.sub(r' Department$', '', r[i]); a = aud.setdefault(r[i + 1], {'genero': {}, 'edad': {}, 'region': {}})
            a[dim][k] = [f(G(r, i + 2)), f(G(r, i + 3)), f(G(r, i + 4))]
camps = {}
for d in diario:
    o = camps.setdefault(d['campana'], {'id': d['campana'], 'grupo': d['grupo'], 'nombre': corto(d['campana']), 'objetivo': OBJ(d['campana']), 'desde': d['fecha'], 'hasta': d['fecha'], 'dias': set()})
    o['desde'] = min(o['desde'], d['fecha']); o['hasta'] = max(o['hasta'], d['fecha']); o['dias'].add(d['fecha'])
for c, o in camps.items():
    o['dias'] = len(o['dias'])
    g = aud.get(c, {}).get('genero', {}); o['alcance'] = sum(v[0] for v in g.values())  # alcance único de la campaña (cada usuario tiene un solo género)
cl = sorted(camps.values(), key=lambda o: o['desde'])
A = {c: {k: sorted(([n] + v for n, v in d.items()), key=lambda x: -x[1]) for k, d in a.items()} for c, a in aud.items()}
fechas = sorted({d['fecha'] for d in diario})
data = {'actualizado': max(fechas), 'corte': '2026-12-11', 'campanas': cl, 'diario': diario, 'creativos': list(cre.values()), 'audiencia': A}
open(out, 'w').write('window.TA_DATA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
for o in cl: print(o['grupo'], o['nombre'], o['desde'], o['hasta'], o['dias'], int(o['alcance']))
print(len(diario), 'filas diarias,', len(cre), 'creativos')
