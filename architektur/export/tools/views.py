"""Generates all derived pages from the poster (same source, different scope)."""
src = open('cloud-data-platform-vision.html', encoding='utf-8').read()
for scope, fname, title in [('onprem', 'onprem-data-architecture.html', 'On-Premises Data Architecture'),
                            ('cloud', 'cloud-architecture.html', 'Cloud Architecture')]:
    s = src.replace('<title>Cloud Data Platform Vision</title>', f'<title>{title}</title>', 1)
    s = s.replace('<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>',
                  f'<script>window.SCOPE="{scope}"</script>\n<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>', 1)
    open(fname, 'w', encoding='utf-8').write(s); print(fname)

# Older page links: show the reference poster, the detailed page adds flows and principles
css = ('<style>html,body{height:auto}#stage{height:92vh;min-height:620px}'
       '.det{max-width:1240px;margin:0 auto;padding:28px max(4vw,16px) 48px;font-size:15px}'
       '.det h2{font-size:22px;font-weight:800;margin:28px 0 8px}.det .lead,.det .note2{color:#5b626d;max-width:80ch}'
       '.det table{width:100%;border-collapse:collapse;font-size:14px}.det th{text-align:left;border-bottom:3px solid currentColor;padding:8px 10px 8px 0}'
       '.det td{border-bottom:1px solid #d9dde3;padding:8px 10px 8px 0;vertical-align:top}.det tr.grp td{font-weight:800;color:#1c6fc4;padding-top:16px}'
       '.det code{font-size:13px}.det .scroll{overflow-x:auto}.pr{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:20px}'
       '.pr h3{font-size:16px;font-weight:800;margin:0 0 4px}.pr p{margin:0;color:#5b626d}</style>')
det = open('export/tools/details.html', encoding='utf-8').read()
s1 = src.replace('<title>Cloud Data Platform Vision</title>', '<title>Intralogistics Architecture</title>', 1)
open('architektur-vollbild.html', 'w', encoding='utf-8').write(s1); print('architektur-vollbild.html')
s2 = src.replace('<title>Cloud Data Platform Vision</title>', '<title>Intralogistics Data Architecture</title>', 1)
s2 = s2.replace('</head>', css + '</head>', 1).replace('</main>', '</main>\n' + det, 1)
open('intralogistik-datenarchitektur.html', 'w', encoding='utf-8').write(s2); print('intralogistik-datenarchitektur.html')
