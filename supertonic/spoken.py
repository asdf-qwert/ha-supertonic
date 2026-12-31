"""Czech sensor values for speech only. Preserve the original Assist text."""
import re
from num2words import num2words

UNITS = {
    '°c': ('stupeň', 'stupně', 'stupňů', 'stupně'),
    '°': ('stupeň', 'stupně', 'stupňů', 'stupně'),
    '%': ('procento', 'procenta', 'procent', 'procenta'),
    'm': ('metr','metry','metrů','metru'),
    'mm': ('milimetr','milimetry','milimetrů','milimetru'),
    'cm': ('centimetr','centimetry','centimetrů','centimetru'),
    'hz': ('hertz','hertzy','hertzů','hertzu'),
    'a': ('ampér','ampéry','ampérů','ampéru'),
    'w': ('watt','watty','wattů','wattu'),
    'kw': ('kilowatt','kilowatty','kilowattů','kilowattu'),
    'v': ('volt','volty','voltů','voltu'),
    'hpa': ('hektopascal','hektopascaly','hektopascalů','hektopascalu'),
    'kwh': ('kilowatthodina','kilowatthodiny','kilowatthodin','kilowatthodiny'),
}
# Leave clock times, numeric dates and dotted addresses intact.
VALUE = re.compile(
    r'(?<![\w:/])(?<!\d[.,])([−-]?)(\d{1,8})(?:[.,](\d{1,6}))?'
    r'(?:[ \u00a0\u202f]*(°\s*[Cc]|°|%|kWh|kW|W|V|hPa|mm|cm|m|Hz|A)(?!\w))?'
    r'(?![\w:/]|[.,]\d)'
)

def words(n, gender='m'):
    if n == 1:
        return {'m':'jeden', 'f':'jedna', 'n':'jedno'}[gender]
    if n == 2 and gender != 'm':
        return 'dvě'
    return num2words(n, lang='cs')

def value(match):
    sign, whole, frac, unit = match.groups()
    unit = re.sub(r'\s+', '', unit or '').lower()
    forms = UNITS.get(unit)
    n = int(whole)
    prefix = 'mínus ' if sign else ''
    decimals = (frac or '').rstrip('0')
    index = 0 if n == 1 else 1 if 2 <= n <= 4 else 2
    if decimals:
        point = ('celá', 'celé', 'celých')[index]
        tail = 'nula ' * (len(decimals) - len(decimals.lstrip('0'))) + words(int(decimals), 'f')
        text = f'{words(n, "f")} {point} {tail}'
        index = 3
    else:
        text = words(n, {'%':'n','kwh':'f'}.get(unit,'m'))
    return prefix + text + (' ' + forms[index] if forms else '')

def spoken(text):
    return VALUE.sub(value, text.replace('℃','°C')).strip()
