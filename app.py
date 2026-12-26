import re
PATTERNS = [('EMAIL', re.compile('\\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}\\b')), ('PHONE', re.compile('(?<!\\w)(?:\\+\\d{1,3}[ -]?)?(?:\\d[ -]?){9,14}\\d(?!\\w)'))]

def mask(text):
    for label, pattern in PATTERNS:
        text = pattern.sub('[' + label + ']', text)
    return text
if __name__ == '__main__':
    import sys
    print(mask(' '.join(sys.argv[1:]) or 'Contact demo@example.org or +90 555 123 4567.'))
