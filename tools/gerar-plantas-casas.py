"""Gera três jogos de plantas de casas para testar o Takeoff (PDF vetorial, sem dependências), reaproveitando o desenho de tools/gerar-planta.py.

  assets/plantas/casa-ridgeway-ranch.pdf     rancho 1 pavimento, 50'-0" x 30'-0", 3 quartos      A-101 planta (3/16" = 1'-0"), A-201 fachada sul
  assets/plantas/casa-birch-cottage.pdf      chalé 32'-0" x 24'-0", 2 quartos                      A-101 planta (1/4" = 1'-0"),  A-201 fachada sul
  assets/plantas/casa-granite-2-andares.pdf  sobrado 36'-0" x 26'-0", 4 quartos, 2 pavimentos     A-101 térreo, A-102 2º pavimento (1/4" = 1'-0"), A-201 fachada sul
Todas em folha tabloide (17" x 11"), com cotas, quadro de janelas e portas e escala gráfica. Plantas fictícias para teste.
Uso: python3 tools/gerar-plantas-casas.py
"""
import math

_src = open('tools/gerar-planta.py', encoding='utf-8').read().split('paginas = []')[0]
exec(compile(_src, 'tools/gerar-planta.py', 'exec'))   # traz W, H, origem, parede, texto, cota, arco_porta, poligono, siding… para este arquivo

E, I = 0.5, 0.375

def carimbo_casa(nome, endereco, titulo, escala, folha, extras=()):
    c.append('1 w 24 24 %d %d re S' % (W - 48, H - 48))
    c.append('1 w 940 24 260 %d re S' % (H - 48))
    for (y, t, tam, f) in ((730, 'KORbuild', 16, 'F2'), (712, 'Planta de exemplo', 9, 'F1'), (640, nome, 14, 'F2'), (622, endereco, 9, 'F1'),
                           (560, titulo, 13, 'F2'), (540, 'SCALE: ' + escala, 10, 'F1'), (120, 'SHEET', 8, 'F1'), (90, folha, 28, 'F2'), (50, 'Prototipo - planta ficticia', 8, 'F1')):
        texto(956, y, t, tam, f)
    for (y, t, tam, f) in extras: texto(956, y, t, tam, f)
    for i, (a, b) in enumerate(((0, 2), (2, 4), (4, 8))):
        if i % 2 == 0: c.append('0 g %.2f 500 %.2f 6 re f' % (956 + a * PT_PE, (b - a) * PT_PE))
    c.append('0 g 0.6 w 956 500 %.2f 6 re S' % (8 * PT_PE))
    for v in (0, 2, 4, 8): texto(956 + v * PT_PE - 2, 488, str(v) + "'", 7)
    texto(956, 474, 'GRAPHIC SCALE', 7, 'F2')
    c.append('0.8 w 1100 440 m 1110 470 l 1120 440 l h S'); texto(1106, 476, 'N', 10, 'F2')

def pes(v):  # 28.5 -> 28'-6"
    p = int(v); i = round((v - p) * 12)
    if i == 12: p, i = p + 1, 0
    return "%d'-%d\"" % (p, i)

def segmentos_externos(Wc, D, lacunas):
    """Paredes externas (linha de centro) com as lacunas das portas de entrada: lacunas = {'s': [(a, b)], 'n': [...], 'l': [...], 'o': [...]}."""
    h = E / 2
    def corta(ini, fim, buracos):
        pos, saida = ini, []
        for a, b in sorted(buracos):
            if a > pos: saida.append((pos, a))
            pos = b
        if pos < fim: saida.append((pos, fim))
        return saida
    for a, b in corta(0, Wc, lacunas.get('s', [])): parede(a, h, b, h, E)
    for a, b in corta(0, Wc, lacunas.get('n', [])): parede(a, D - h, b, D - h, E)
    for a, b in corta(0, D, lacunas.get('o', [])): parede(h, a, h, b, E)
    for a, b in corta(0, D, lacunas.get('l', [])): parede(Wc - h, a, Wc - h, b, E)

def janela_planta(x1, y1, x2, y2):
    if y1 == y2: c.append('1 g %.2f %.2f %.2f %.2f re f 0 g' % (px(x1), py(y1 - E / 2), (x2 - x1) * PT_PE, E * PT_PE))
    else: c.append('1 g %.2f %.2f %.2f %.2f re f 0 g' % (px(x1 - E / 2), py(y1), E * PT_PE, (y2 - y1) * PT_PE))
    for d in (-0.2, 0, 0.2):
        if y1 == y2: linha(px(x1), py(y1 + d), px(x2), py(y2 + d), 0.4)
        else: linha(px(x1 + d), py(y1), px(x2 + d), py(y2), 0.4)

def desenhar_planta(casa, andar):
    Wc, D = casa['W'], casa['D']
    a = casa['andares'][andar]
    segmentos_externos(Wc, D, a.get('lacunas', {}))
    for (x1, y1, x2, y2) in a['paredes']: parede(x1, y1, x2, y2, I)
    for (hx, hy, r, a0, a1) in a['portas']: arco_porta(hx, hy, r, a0, a1)
    for (x1, y1, x2, y2) in a['janelas']: janela_planta(x1, y1, x2, y2)
    for (x1, y1, x2, y2) in a['janelas']:   # etiqueta W1 do lado de fora
        if y1 == y2: texto(px((x1 + x2) / 2), py(y1 - 1.7 if y1 < D / 2 else y1 + 0.9), 'W1', 7, 'F2', centro=True)
        else: texto(px(x1 - 1.9 if x1 < Wc / 2 else x1 + 0.9), py((y1 + y2) / 2 - 0.3), 'W1', 7, 'F2', centro=True)
    for (x, y, t) in a['salas']: texto(px(x), py(y), t, 8, 'F2', centro=True)
    for (x1, y1, x2, y2) in a.get('escada', []):   # degraus
        ret(x1, y1, x2, y2, 0.6)
        yy = y1 + 0.9
        while yy < y2 - 0.2: lp(x1, yy, x2, yy, 0.3); yy += 0.9
    cota(0, D + 3, Wc, D + 3, pes(Wc))
    cota(-3, 0, -3, D, pes(D))
    for (u, v) in a.get('cotas_dir', []): cota(Wc + 3, u, Wc + 3, v, pes(v - u), -1)

def desenhar_fachada(casa, base_y, escala_txt):
    Wc, D, pav = casa['W'], casa['D'], casa['pavimentos']
    beiral = 9.0 * pav
    cumeeira = beiral + (D / 2) * 0.5   # telhado 6/12
    ret(0, 0, Wc, beiral, 1.2); siding(0, Wc, 0, beiral)
    poligono([(-1, beiral - 0.5), (Wc + 1, beiral - 0.5), (Wc + 1, beiral + 0.2), (Wc, beiral + 0.2), (Wc, cumeeira), (0, cumeeira), (0, beiral + 0.2), (-1, beiral + 0.2)], 1.0)
    yy = beiral + 0.7
    while yy < cumeeira - 0.1:
        c.append('0.6 G'); lp(0, yy, Wc, yy, 0.25); c.append('0 G'); yy += 0.6
    texto(px(Wc / 2), py(beiral + (cumeeira - beiral) / 2), 'ASPHALT SHINGLES', 7, 'F2', centro=True)
    if pav == 2:
        c.append('0.5 G'); lp(0, 9, Wc, 9, 0.6); c.append('0 G'); texto(px(Wc + 0.4), py(9) - 2, 'FLOOR LINE', 6)
    for (x1, x2, sill, head) in casa['janelas_fachada']: janela_elev(x1, sill, x2, head, 'W1')
    xa, xb = casa['porta']
    ret(xa, 0, xb, 6.667, 0.9, '1 g'); ret(xa + 0.3, 0.3, xb - 0.3, 6.367, 0.4); texto(px((xa + xb) / 2), py(6.667) + 4, 'D1', 7, 'F2', centro=True)
    lp(-3, 0, Wc + 3, 0, 1.6); texto(px(-2.8), py(0) + 3, 'GRADE', 6)
    cota(0, -2.5, Wc, -2.5, pes(Wc), -1)
    cota(-2, 0, -2, beiral, pes(beiral)); cota(Wc + 2, 0, Wc + 2, cumeeira, pes(cumeeira), -1)
    texto(px(Wc / 2), py(-4.0), 'SOUTH ELEVATION   ' + escala_txt, 9, 'F2', centro=True)

QUADRO = ((440, 'WINDOW / DOOR SCHEDULE', 8, 'F2'), (426, 'W1  4\'-0" x 4\'-0"  (sill 3\'-0")', 8, 'F1'), (402, 'D1  3\'-0" x 6\'-8"  (entry door)', 8, 'F1'))

CASAS = []

# ---------- 1) Ridgeway Ranch: 50' x 30', 1 pavimento ----------
CASAS.append({
    'arquivo': 'assets/plantas/casa-ridgeway-ranch.pdf', 'nome': 'RIDGEWAY RANCH', 'endereco': '14 Ridgeway Rd, Concord, NH', 'W': 50, 'D': 30, 'pavimentos': 1,
    'pt': 13.5, 'escala': '3/16" = 1\'-0"', 'x0': 110.0, 'y0': 190.0, 'porta': (20, 23),
    'janelas_fachada': [(6, 10, 3, 7), (13, 17, 3, 7), (29, 33, 3, 7), (41, 45, 3, 7)],
    'andares': [{
        'lacunas': {'s': [(20, 23)]},
        'paredes': [(26, E, 26, 12), (26, 16, 26, 30 - E), (26, 12, 31, 12), (34, 12, 42, 12), (45, 12, 50 - E, 12), (38, E, 38, 12),
                    (26, 16, 38, 16), (41, 16, 50 - E, 16), (36, 16, 36, 22), (36, 25, 36, 30 - E)],
        'portas': [(20, E / 2, 3, 0, 90), (31, 12, 3, 0, -90), (42, 12, 3, 0, -90), (38, 16, 3, 0, 90), (36, 22, 3, 90, 0)],
        'janelas': [(6, E / 2, 10, E / 2), (13, E / 2, 17, E / 2), (29, E / 2, 33, E / 2), (41, E / 2, 45, E / 2),
                    (4, 30 - E / 2, 9, 30 - E / 2), (14, 30 - E / 2, 19, 30 - E / 2), (29, 30 - E / 2, 33, 30 - E / 2), (41, 30 - E / 2, 46, 30 - E / 2),
                    (E / 2, 6, E / 2, 11), (E / 2, 20, E / 2, 25), (50 - E / 2, 4, 50 - E / 2, 8), (50 - E / 2, 20, 50 - E / 2, 25)],
        'salas': [(12, 7, 'LIVING ROOM'), (12, 22, 'KITCHEN / DINING'), (32, 6, 'BEDROOM 2'), (44, 6, 'BEDROOM 3'), (38, 14, 'HALL'), (31, 23, 'MASTER BATH'), (43, 23, 'MASTER BEDROOM')],
        'cotas_dir': [(0, 12), (12, 16), (16, 30)],
    }],
    'folhas': [('A-101', 'FIRST FLOOR PLAN', 'planta', 0), ('A-201', 'SOUTH ELEVATION', 'fachada', None)],
})

# ---------- 2) Birch Cottage: 32' x 24', 1 pavimento ----------
CASAS.append({
    'arquivo': 'assets/plantas/casa-birch-cottage.pdf', 'nome': 'BIRCH COTTAGE', 'endereco': '7 Birch Ln, Nashua, NH', 'W': 32, 'D': 24, 'pavimentos': 1,
    'pt': 18.0, 'escala': '1/4" = 1\'-0"', 'x0': 110.0, 'y0': 190.0, 'porta': (6, 9),
    'janelas_fachada': [(13, 17, 3, 7), (24, 28, 3, 7)],
    'andares': [{
        'lacunas': {'s': [(6, 9)]},
        'paredes': [(20, E, 20, 4), (20, 7, 20, 11), (20, 13.5, 20, 18), (20, 21, 20, 24 - E), (20 + E, 10, 32 - E, 10), (20 + E, 15, 32 - E, 15)],
        'portas': [(6, E / 2, 3, 0, 90), (20, 4, 3, 90, 0), (20, 11, 2.5, 90, 0), (20, 18, 3, 90, 0)],
        'janelas': [(13, E / 2, 17, E / 2), (24, E / 2, 28, E / 2), (5, 24 - E / 2, 10, 24 - E / 2), (13, 24 - E / 2, 18, 24 - E / 2), (24, 24 - E / 2, 28, 24 - E / 2),
                    (E / 2, 6, E / 2, 11), (E / 2, 15, E / 2, 20), (32 - E / 2, 3, 32 - E / 2, 7), (32 - E / 2, 18, 32 - E / 2, 22)],
        'salas': [(10, 7, 'LIVING ROOM'), (10, 18, 'KITCHEN'), (26, 5, 'BEDROOM 1'), (26, 12.3, 'BATH'), (26, 19.5, 'BEDROOM 2')],
        'cotas_dir': [(0, 10), (10, 15), (15, 24)],
    }],
    'folhas': [('A-101', 'FIRST FLOOR PLAN', 'planta', 0), ('A-201', 'SOUTH ELEVATION', 'fachada', None)],
})

# ---------- 3) Granite Two-Story: 36' x 26', 2 pavimentos ----------
CASAS.append({
    'arquivo': 'assets/plantas/casa-granite-2-andares.pdf', 'nome': 'GRANITE TWO-STORY', 'endereco': '230 Granite St, Manchester, NH', 'W': 36, 'D': 26, 'pavimentos': 2,
    'pt': 18.0, 'escala': '1/4" = 1\'-0"', 'x0': 110.0, 'y0': 190.0, 'porta': (14, 17),
    'janelas_fachada': [(4, 8, 3, 7), (22, 27, 3, 7), (4, 8, 12, 16), (14, 18, 12, 16), (27, 31, 12, 16)],
    'andares': [{   # térreo
        'lacunas': {'s': [(14, 17)]},
        'paredes': [(18, E, 18, 6), (18, 12, 18, 16), (E, 16, 8, 16), (12, 16, 22, 16), (30, 16, 36 - E, 16), (12, 16, 12, 19), (12, 21.5, 12, 26 - E), (18, 16, 18, 26 - E)],
        'portas': [(14, E / 2, 3, 0, 90), (12, 19, 2.5, 90, 0)],
        'janelas': [(4, E / 2, 8, E / 2), (22, E / 2, 27, E / 2), (22, 26 - E / 2, 28, 26 - E / 2), (3, 26 - E / 2, 8, 26 - E / 2),
                    (E / 2, 5, E / 2, 10), (36 - E / 2, 4, 36 - E / 2, 9), (36 - E / 2, 18, 36 - E / 2, 23)],
        'salas': [(9, 7, 'LIVING ROOM'), (27, 7, 'DINING'), (27, 21, 'KITCHEN'), (6, 16.9, 'HALL'), (15, 21, 'POWDER')],
        'escada': [(2, 18, 9, 25)],
        'cotas_dir': [(0, 16), (16, 26)],
    }, {            # segundo pavimento
        'lacunas': {},
        'paredes': [(E, 13, 1, 13), (4, 13, 15, 13), (18, 13, 27, 13), (30, 13, 36 - E, 13), (12, E, 12, 13), (24, E, 24, 13),
                    (10, 17, 13, 17), (16, 17, 36 - E, 17), (10, 17, 10, 26 - E), (26, 17, 26, 19), (26, 22, 26, 26 - E)],
        'portas': [(1, 13, 3, 0, -90), (15, 13, 3, 0, -90), (27, 13, 3, 0, -90), (13, 17, 3, 0, 90), (26, 19, 3, 90, 0)],
        'janelas': [(3, E / 2, 8, E / 2), (15, E / 2, 20, E / 2), (27, E / 2, 32, E / 2), (13, 26 - E / 2, 18, 26 - E / 2), (29, 26 - E / 2, 33, 26 - E / 2),
                    (E / 2, 3, E / 2, 8), (36 - E / 2, 4, 36 - E / 2, 9), (36 - E / 2, 19, 36 - E / 2, 24)],
        'salas': [(6, 6, 'BEDROOM 2'), (18, 6, 'BEDROOM 3'), (30, 6, 'BEDROOM 4'), (23, 14.8, 'HALL'), (18, 22, 'MASTER BEDROOM'), (31, 22, 'MASTER BATH')],
        'escada': [(2, 14, 9, 25)],
        'cotas_dir': [(0, 13), (13, 17), (17, 26)],
    }],
    'folhas': [('A-101', 'FIRST FLOOR PLAN', 'planta', 0), ('A-102', 'SECOND FLOOR PLAN', 'planta', 1), ('A-201', 'SOUTH ELEVATION', 'fachada', None)],
})

def escrever(caminho, paginas, titulo):
    objs = [b'', b'', b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>', b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>']
    kids = []
    for conteudo in paginas:
        n = len(objs) + 1
        kids.append(n)
        objs.append(b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents %d 0 R >>' % (W, H, n + 1))
        objs.append(b'<< /Length %d >>\nstream\n' % len(conteudo) + conteudo + b'\nendstream')
    objs[0] = b'<< /Type /Catalog /Pages 2 0 R >>'
    objs[1] = b'<< /Type /Pages /Kids [' + b' '.join(b'%d 0 R' % k for k in kids) + b'] /Count %d >>' % len(kids)
    saida = bytearray(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n')
    offs = []
    for i, o in enumerate(objs, 1):
        offs.append(len(saida)); saida += b'%d 0 obj\n' % i + o + b'\nendobj\n'
    xref = len(saida)
    saida += b'xref\n0 %d\n0000000000 65535 f \n' % (len(objs) + 1) + b''.join(b'%010d 00000 n \n' % o for o in offs)
    saida += b'trailer\n<< /Size %d /Root 1 0 R /Info << /Title (%s) /Producer (KORbuild) >> >>\nstartxref\n%d\n%%%%EOF\n' % (len(objs) + 1, titulo.encode('latin-1'), xref)
    open(caminho, 'wb').write(saida)

for casa in CASAS:
    paginas = []
    for (folha, titulo, tipo, andar) in casa['folhas']:
        c = []
        if tipo == 'planta':
            origem(casa['pt'], casa['x0'], casa['y0'])
            desenhar_planta(casa, andar)
            carimbo_casa(casa['nome'], casa['endereco'], titulo, casa['escala'], folha, QUADRO)
        else:
            origem(casa['pt'], casa['x0'], 150.0)
            desenhar_fachada(casa, 150.0, casa['escala'])
            carimbo_casa(casa['nome'], casa['endereco'], titulo, casa['escala'], folha, QUADRO + ((380, 'SIDING: VINYL LAP, 4" EXPOSURE', 8, 'F1'),))
        paginas.append('\n'.join(c).encode('latin-1'))
    escrever(casa['arquivo'], paginas, casa['nome'] + ' - ' + ', '.join(f[0] for f in casa['folhas']))
    print('ok', casa['arquivo'], len(paginas), 'folhas')
