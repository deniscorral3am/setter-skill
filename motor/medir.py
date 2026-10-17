#!/usr/bin/env python3
"""Mide cuánto tardas en responder a tus leads (la ley de los 60 segundos).

Acepta:
  - Exportaciones de chats de WhatsApp (.txt, «Exportar chat → Sin archivos»), una o varias, o una carpeta con ellas.
  - Un CSV con una fila por lead y dos columnas de fecha: cuándo escribió/entró el lead y cuándo respondiste
    (se detectan solas por el nombre; si no, --entrada y --respuesta).

Uso:
  python3 medir.py <archivo|carpeta> [...] --yo "Denis"         # WhatsApp: tu nombre tal como sale en el chat
  python3 medir.py leads.csv [--entrada created_at --respuesta first_reply_at]
  python3 medir.py ... --json informe.json                       # además guarda el resultado
"""
import argparse, csv, json, re, statistics, sys
from datetime import datetime
from pathlib import Path

# «[17/10/26, 19:19:05] Nombre: texto» (iPhone) y «17/10/26 19:19 - Nombre: texto» (Android)
WA_LINE = re.compile(
    r'^‎?\[?(\d{1,2})[/.-](\d{1,2})[/.-](\d{2,4}),?\s+(\d{1,2}):(\d{2})(?::(\d{2}))?\s*([ap]\.?\s?m\.?)?\]?\s*(?:-\s*)?([^:]+?):\s',
    re.I)
IN_COLS = ['created_at', 'creado', 'fecha_entrada', 'entrada', 'lead_at', 'fecha', 'date', 'created', 'timestamp']
OUT_COLS = ['first_reply_at', 'primera_respuesta', 'respuesta', 'respondido', 'replied_at', 'first_response', 'reply_at']
DATE_FORMATS = ['%Y-%m-%dT%H:%M:%S.%f%z', '%Y-%m-%dT%H:%M:%S%z', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%d %H:%M:%S',
                '%Y-%m-%d %H:%M', '%d/%m/%Y %H:%M:%S', '%d/%m/%Y %H:%M', '%d/%m/%y %H:%M', '%m/%d/%Y %H:%M']


def parse_date(s):
    s = (s or '').strip().replace('Z', '+00:00')
    if not s:
        return None
    try:
        return datetime.fromisoformat(s).replace(tzinfo=None)
    except ValueError:
        pass
    for f in DATE_FORMATS:
        try:
            return datetime.strptime(s, f).replace(tzinfo=None)
        except ValueError:
            continue
    return None


def wa_messages(path):
    msgs = []
    for line in path.read_text(encoding='utf-8', errors='ignore').splitlines():
        m = WA_LINE.match(line)
        if not m:
            continue
        d, mo, y, h, mi, se, ampm, who = m.groups()
        y = int(y) + (2000 if len(y) == 2 else 0)
        h = int(h)
        if ampm:
            pm = ampm.lower().startswith('p')
            h = (h % 12) + (12 if pm else 0)
        try:
            t = datetime(y, int(mo), int(d), h, int(mi), int(se or 0))
        except ValueError:   # formato mes/día
            t = datetime(y, int(d), int(mo), h, int(mi), int(se or 0))
        msgs.append((t, who.strip().lstrip('‎~ ')))
    return msgs


def wa_delays(path, yo, pausa_h):
    """Un «turno» empieza cuando el lead escribe tras tu último mensaje (o tras `pausa_h` horas de silencio).
    El retraso es lo que tardas en contestar al primer mensaje de ese turno."""
    msgs = wa_messages(path)
    if not msgs:
        return [], 0
    people = {w for _, w in msgs}
    mine = {w for w in people if yo and yo.lower() in w.lower()}
    if not mine:
        return None, 0
    delays, sin_respuesta, waiting_since, last, last_who_mine = [], 0, None, None, False
    for t, who in msgs:
        if who in mine:
            if waiting_since is not None:
                delays.append((t - waiting_since).total_seconds())
                waiting_since = None
        else:
            gap = last is None or (t - last).total_seconds() > pausa_h * 3600
            if waiting_since is None and (gap or last_who_mine):
                waiting_since = t
        last, last_who_mine = t, who in mine
    if waiting_since is not None:
        sin_respuesta += 1
    return delays, sin_respuesta


def csv_delays(path, col_in, col_out):
    with path.open(newline='', encoding='utf-8-sig') as f:
        sample = f.read(4096); f.seek(0)
        dialect = csv.Sniffer().sniff(sample, delimiters=',;\t') if sample else csv.excel
        rows = list(csv.DictReader(f, dialect=dialect))
    if not rows:
        return [], 0
    cols = {c.lower().strip(): c for c in rows[0].keys() if c}
    ci = cols.get(col_in.lower()) if col_in else next((cols[c] for c in IN_COLS if c in cols), None)
    co = cols.get(col_out.lower()) if col_out else next((cols[c] for c in OUT_COLS if c in cols), None)
    if not ci or not co:
        sys.exit(f'No encuentro las columnas de fecha en {path.name}. Columnas: {", ".join(cols.values())}\n'
                 f'Pásalas con --entrada <columna> --respuesta <columna>.')
    delays, sin = [], 0
    for r in rows:
        a, b = parse_date(r.get(ci)), parse_date(r.get(co))
        if not a:
            continue
        if not b:
            sin += 1
            continue
        if b >= a:
            delays.append((b - a).total_seconds())
    return delays, sin


def fmt(s):
    if s < 60: return f'{s:.0f} s'
    if s < 3600: return f'{s / 60:.0f} min'
    if s < 86400: return f'{s / 3600:.1f} h'
    return f'{s / 86400:.1f} días'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('rutas', nargs='+')
    ap.add_argument('--yo', help='tu nombre tal como aparece en los chats de WhatsApp')
    ap.add_argument('--entrada'); ap.add_argument('--respuesta')
    ap.add_argument('--pausa', type=float, default=12, help='horas de silencio que abren una conversación nueva (12)')
    ap.add_argument('--json')
    a = ap.parse_args()

    files = []
    for r in a.rutas:
        p = Path(r).expanduser()
        files += sorted(x for x in p.rglob('*') if x.suffix.lower() in ('.txt', '.csv')) if p.is_dir() else [p]
    delays, sin, chats, avisos = [], 0, 0, []
    for p in files:
        if p.suffix.lower() == '.csv':
            d, s = csv_delays(p, a.entrada, a.respuesta)
        else:
            if not a.yo:
                sys.exit('Para chats de WhatsApp pasa --yo "<tu nombre en el chat>"')
            d, s = wa_delays(p, a.yo, a.pausa)
            if d is None:
                avisos.append(f'{p.name}: no aparece «{a.yo}», lo salto'); continue
            chats += 1
        delays += d; sin += s

    for w in avisos:
        print('aviso:', w, file=sys.stderr)
    total = len(delays) + sin
    if not total:
        sys.exit('No he encontrado ningún mensaje de lead que medir.')
    pct = lambda n: round(100 * n / total)
    tramos = [('< 60 s', 60), ('< 5 min', 300), ('< 1 h', 3600), ('< 24 h', 86400)]
    res = {
        'mensajes_medidos': total,
        'chats': chats or None,
        'mediana_s': statistics.median(delays) if delays else None,
        'media_s': statistics.mean(delays) if delays else None,
        'tramos': {k: pct(sum(1 for x in delays if x < lim)) for k, lim in tramos},
        'mas_de_24h_pct': pct(sum(1 for x in delays if x >= 86400)),
        'sin_respuesta_pct': pct(sin),
    }
    print(f'\nLeads / turnos medidos: {total}' + (f' en {chats} chats' if chats else ''))
    if delays:
        print(f'Mediana de respuesta:   {fmt(res["mediana_s"])}')
        print(f'Media de respuesta:     {fmt(res["media_s"])}')
    for k, v in res['tramos'].items():
        print(f'{"Respondidos " + k + ":":<24}{v:>3} %')
    print(f'Más de 24 h:            {res["mas_de_24h_pct"]:>3} %')
    print(f'Sin responder:          {res["sin_respuesta_pct"]:>3} %')
    if a.json:
        Path(a.json).expanduser().write_text(json.dumps(res, ensure_ascii=False, indent=2))
        print(f'\nGuardado en {a.json}')


if __name__ == '__main__':
    main()
