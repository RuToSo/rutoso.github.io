"""Legt apps.json an: alle Dateien unter apps/ mit Größe,
für APKs zusätzlich SHA-256-Prüfsumme und Fingerabdruck des Signaturzertifikats.
Läuft im Workflow app-liste.yml. Werte bekannter APKs werden aus der alten apps.json übernommen."""
import hashlib, json, os, re, struct, subprocess

V2, V3, V31 = 0x7109871a, 0xf05368c0, 0x1b93ad61


def stueck(b, pos):
    """liest ein Feld mit vorangestellter 4-Byte-Länge"""
    n = struct.unpack_from('<I', b, pos)[0]
    return b[pos + 4:pos + 4 + n], pos + 4 + n


def zertifikat(pfad):
    """SHA-256 des ersten Signer-Zertifikats aus dem APK Signing Block (v3, sonst v2), als AB:CD:…"""
    with open(pfad, 'rb') as f:
        daten = f.read()
    eocd = daten.rfind(b'PK\x05\x06')
    if eocd < 0:
        return None
    cd = struct.unpack_from('<I', daten, eocd + 16)[0]
    if daten[cd - 16:cd] != b'APK Sig Block 42':
        return None
    groesse = struct.unpack_from('<Q', daten, cd - 24)[0]
    block = daten[cd - groesse - 8:cd - 24]
    paare, pos = {}, 8
    while pos < len(block):
        n = struct.unpack_from('<Q', block, pos)[0]
        art = struct.unpack_from('<I', block, pos + 8)[0]
        paare[art] = block[pos + 12:pos + 8 + n]
        pos += 8 + n
    for art in (V31, V3, V2):
        if art not in paare:
            continue
        signer_liste, _ = stueck(paare[art], 0)
        signer, _ = stueck(signer_liste, 0)
        signiert, _ = stueck(signer, 0)
        _, p = stueck(signiert, 0)          # Digests überspringen
        zerts, _ = stueck(signiert, p)
        der, _ = stueck(zerts, 0)
        h = hashlib.sha256(der).hexdigest().upper()
        return ':'.join(h[i:i + 2] for i in range(0, 64, 2))
    return None


VERSION = re.compile(r'^(.+?)[-_ ]v?(\d+(?:\.\d+)*)\.apk$', re.I)


def neueste(eintraege):
    """je App-Ordner die APK mit der höchsten Versionsnummer"""
    beste = {}
    for d in eintraege:
        ordner, name = os.path.split(d['p'])
        m = VERSION.match(name)
        if not m:
            continue
        v = tuple(int(x) for x in m.group(2).split('.'))
        if ordner not in beste or v > beste[ordner][0]:
            beste[ordner] = (v, d)
    return beste


def pruefen(vorher, nachher):
    """Upload-Schutz: neue APK braucht höhere Version und denselben Signaturschlüssel"""
    probleme = []
    alt, neu = neueste(vorher), neueste(nachher)
    for ordner, (v, d) in neu.items():
        if ordner not in alt:
            continue
        va, da = alt[ordner]
        app = os.path.basename(ordner)
        if d['p'] == da['p'] and d.get('o') == da.get('o'):
            continue
        punkt = lambda t: '.'.join(map(str, t))
        if v < va:
            probleme.append(f'**{app}:** Die neueste Datei ist jetzt `{os.path.basename(d["p"])}`, vorher war es `{os.path.basename(da["p"])}`. Die Versionsnummer ist gesunken – Handys mit {punkt(va)} bekommen das nicht als Update.')
        elif v == va:
            probleme.append(f'**{app}:** `{os.path.basename(d["p"])}` wurde mit derselben Versionsnummer {punkt(v)} ersetzt. Handys, die {punkt(v)} schon haben, bekommen die neue Datei nicht. Bitte die Versionsnummer hochsetzen.')
        if d.get('z') and da.get('z') and d['z'] != da['z']:
            probleme.append(f'**{app}:** `{os.path.basename(d["p"])}` ist mit einem anderen Schlüssel signiert als die Version davor. Android lehnt das Update auf installierten Handys ab.\n  - vorher: `{da["z"]}`\n  - jetzt: `{d["z"]}`')
    return probleme


def main():
    alt = {}
    alte_liste = []
    try:
        with open('apps.json', encoding='utf-8') as f:
            alte_liste = json.load(f).get('dateien', [])
            alt = {d['p']: d for d in alte_liste if d.get('o')}
    except (OSError, ValueError):
        pass
    roh = subprocess.run(['git', 'ls-tree', '-r', '-l', '-z', 'HEAD', 'apps/'],
                         capture_output=True, check=True).stdout.decode('utf-8')
    dateien = []
    for zeile in filter(None, roh.split('\0')):
        info, pfad = zeile.split('\t', 1)
        _, art, oid, groesse = info.split()
        if art != 'blob':
            continue
        d = {'p': pfad, 's': int(groesse) if groesse.isdigit() else 0}
        if pfad.lower().endswith('.apk'):
            vorher = alt.get(pfad)
            if vorher and vorher.get('o') == oid and vorher.get('h'):
                d.update(o=oid, h=vorher['h'], z=vorher.get('z'))
            elif os.path.exists(pfad):
                with open(pfad, 'rb') as f:
                    d.update(o=oid, h=hashlib.sha256(f.read()).hexdigest(), z=zertifikat(pfad))
        dateien.append(d)
    dateien.sort(key=lambda d: d['p'])
    with open('apps.json', 'w', encoding='utf-8') as f:
        json.dump({'dateien': dateien}, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')
    print(len(dateien), 'Dateien,', sum(1 for d in dateien if d.get('z')), 'APKs mit Signatur')
    probleme = pruefen(alte_liste, dateien) if alte_liste else []
    if probleme:
        with open(os.environ.get('RUNNER_TEMP', '/tmp') + '/upload-pruefung.md', 'w', encoding='utf-8') as f:
            f.write('Beim letzten Hochladen ist dem Upload-Schutz etwas aufgefallen:\n\n')
            f.write('\n'.join('- ' + p for p in probleme))
            f.write('\n\nDie App-Liste wurde trotzdem aktualisiert. Bitte prüfen und eine korrigierte Version hochladen.\n')
        print('\n'.join(probleme))


if __name__ == '__main__':
    main()
