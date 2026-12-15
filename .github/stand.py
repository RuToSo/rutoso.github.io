# Setzt das „Stand“-Datum jeder HTML-Seite auf den Tag ihrer letzten Änderung.
# Quelle ist die Git-Historie: der letzte Commit, der die Datei geändert hat.
# Commits mit [ohne-stand] in der Nachricht zählen nicht (z. B. Tippfehler oder dieser Workflow selbst).
# Ältere Commits, die nur Technik geändert haben, stehen in .github/stand-ignorieren.txt (ein Hash pro Zeile).
#
# Angepasst werden, falls vorhanden:
#   - die Fußzeile:          <span class="stand" data-datum="…"> · Stand: 01.12.2026</span>
#   - der Stand in Rechtstexten: <p class="leise">Stand: 01.12.2026</p>
#   - der Monats-Hinweis:    <p class="hinweis" …>Stand: Dezember 2026</p>
# Sprache nach Ordner: en/ → Englisch, sv/ → Schwedisch, sonst Deutsch.
import os
import re
import subprocess

MONATE = {
    'de': ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'],
    'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
    'sv': ['januari', 'februari', 'mars', 'april', 'maj', 'juni', 'juli', 'augusti', 'september', 'oktober', 'november', 'december'],
}
KURZ = {
    'en': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
    'sv': ['jan', 'feb', 'mar', 'apr', 'maj', 'jun', 'jul', 'aug', 'sep', 'okt', 'nov', 'dec'],
}

FUSS = re.compile(r'<span class="stand" data-datum="[^"]*">[^<]*</span>')
RECHT = re.compile(r'(<p class="leise">)Stand: [0-9.]+(</p>)')
HINWEIS = re.compile(r'(<p class="hinweis"[^>]*>)(?:Stand: |As of |Läget i )[^<]*(</p>)')


def git(*args):
    return subprocess.run(['git', *args], capture_output=True, text=True, check=True).stdout.strip()


def sprache(pfad):
    if pfad.startswith('en/'):
        return 'en'
    if pfad.startswith('sv/'):
        return 'sv'
    return 'de'


def ignorieren():
    try:
        with open('.github/stand-ignorieren.txt', encoding='utf-8') as f:
            return [z.split('#')[0].strip() for z in f if z.split('#')[0].strip()]
    except FileNotFoundError:
        return []


def letzte_aenderung(pfad, ohne):
    for zeile in git('log', '--format=%H %ad', '--date=format-local:%Y-%m-%d',
                     '--invert-grep', '-F', '--grep=[ohne-stand]', '--', pfad).splitlines():
        h, datum = zeile.split()
        if not any(h.startswith(x) for x in ohne):
            return datum
    return ''


def main():
    os.environ['TZ'] = 'Europe/Berlin'
    geaendert = []
    ohne = ignorieren()
    for pfad in git('ls-files', '*.html').splitlines():
        datum = letzte_aenderung(pfad, ohne)
        if not datum:
            continue
        j, m, t = (int(x) for x in datum.split('-'))
        s = sprache(pfad)
        if s == 'de':
            fuss = f' · Stand: {t:02d}.{m:02d}.{j}'
            monat = f'Stand: {MONATE["de"][m - 1]} {j}'
        elif s == 'en':
            fuss = f' · Updated: {t} {KURZ["en"][m - 1]} {j}'
            monat = f'As of {MONATE["en"][m - 1]} {j}'
        else:
            fuss = f' · Uppdaterad: {t} {KURZ["sv"][m - 1]} {j}'
            monat = f'Läget i {MONATE["sv"][m - 1]} {j}'

        with open(pfad, encoding='utf-8') as f:
            alt = f.read()
        neu = FUSS.sub(f'<span class="stand" data-datum="{datum}">{fuss}</span>', alt)
        neu = RECHT.sub(rf'\g<1>Stand: {t:02d}.{m:02d}.{j}\g<2>', neu)
        neu = HINWEIS.sub(rf'\g<1>{monat}\g<2>', neu)
        if neu != alt:
            with open(pfad, 'w', encoding='utf-8') as f:
                f.write(neu)
            geaendert.append(f'{pfad} → {datum}')

    print('\n'.join(geaendert) if geaendert else 'Alle Daten stimmen schon.')


if __name__ == '__main__':
    main()
