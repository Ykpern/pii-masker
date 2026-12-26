from redaction_engine import mask
assert mask('demo@example.org') == '[EMAIL]'
assert '[PHONE]' in mask('Call +90 555 123 4567')
assert mask('No sensitive patterns') == 'No sensitive patterns'
print('Mask tests passed')
