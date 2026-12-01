"""Erzeugt die Teilansichten aus der Gesamttafel (gleiche Quelle, anderer Ausschnitt)."""
src = open('cloud-data-platform-vision.html', encoding='utf-8').read()
for scope, fname, title in [('onprem', 'onprem-data-architecture.html', 'On-Premises Data Architecture'),
                            ('cloud', 'cloud-architecture.html', 'Cloud Architecture')]:
    s = src.replace('<title>Cloud Data Platform Vision</title>', f'<title>{title}</title>', 1)
    s = s.replace('<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>',
                  f'<script>window.SCOPE="{scope}"</script>\n<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>', 1)
    open(fname, 'w', encoding='utf-8').write(s); print(fname)
