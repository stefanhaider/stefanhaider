"""Builds .drawio and .vsdx from the models in export/build (see extract.js).
Usage (in architektur/): python export/tools/build.py <unpacked vsdx template folder>"""
import json, base64, os, sys, shutil, zipfile, uuid, html
from xml.sax.saxutils import escape, quoteattr

BUILD = 'export/build'; OUT = 'export'
PAGES = [(p['id'], p['title']) for p in json.load(open('export/tools/pages.json'))]
NAME = 'Cloud-Data-Platform-Architecture'

def img_file(it):
    return os.path.join(BUILD, it['file']) if it['t'] == 'raster' else os.path.join('logos', it['k'] + '.png')

def norm(m):
    ox, oy = m.get('vb', [0, 0])[:2]
    for it in m['items']:
        if 'x' in it: it['x'] -= ox; it['y'] -= oy
        if 'pts' in it: it['pts'] = [[p[0] - ox, p[1] - oy] for p in it['pts']]
        if 'p1' in it: it['p1'] = [it['p1'][0] - ox, it['p1'][1] - oy]; it['p2'] = [it['p2'][0] - ox, it['p2'][1] - oy]
    return m

def hexcol(c):
    if not c or not c.startswith('#'): return None
    c = c[1:]
    if len(c) == 3: c = ''.join(ch * 2 for ch in c)
    return '#' + c.upper()

# ---------------- draw.io ----------------
def drawio():
    diagrams = []
    for st, title in PAGES:
        m = norm(json.load(open(f'{BUILD}/model-{st}.json')))
        cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
        n = 2
        for it in m['items']:
            cid = f'c{n}'; n += 1
            t = it['t']
            if t == 'rect':
                fill = hexcol(it['fill']) or 'none'; stroke = hexcol(it['stroke']) or 'none'
                style = (f"rounded={1 if it['rx'] > 0 else 0};absoluteArcSize=1;arcSize={round(it['rx']*2,1)};"
                         f"fillColor={fill};strokeColor={stroke};strokeWidth={round(it['sw'],2)};html=1;"
                         + ('dashed=1;dashPattern=5 4;' if it['dash'] else ''))
                cells.append(f'<mxCell id="{cid}" value="" style="{style}" vertex="1" parent="1"><mxGeometry x="{it["x"]:.1f}" y="{it["y"]:.1f}" width="{it["w"]:.1f}" height="{it["h"]:.1f}" as="geometry"/></mxCell>')
            elif t == 'text':
                align = {'start': 'left', 'middle': 'center', 'end': 'right'}[it['anchor']]
                pad = 6; w = it['w'] * 1.12 + pad
                x = it['x'] - (0 if align == 'left' else (w - it['w']) / 2 if align == 'center' else w - it['w'])
                style = (f"text;html=0;align={align};verticalAlign=middle;fontSize={round(it['fs'],1)};"
                         f"fontStyle={1 if it['fw'] >= 700 else 0};fontColor={hexcol(it['fill']) or '#000000'};"
                         "fontFamily=Figtree;spacing=0;whiteSpace=nowrap;strokeColor=none;fillColor=none;")
                cells.append(f'<mxCell id="{cid}" value={quoteattr(it["txt"])} style="{style}" vertex="1" parent="1"><mxGeometry x="{x:.1f}" y="{it["y"]:.1f}" width="{w:.1f}" height="{it["h"]:.1f}" as="geometry"/></mxCell>')
            elif t in ('image', 'raster'):
                b64 = base64.b64encode(open(img_file(it), 'rb').read()).decode()
                style = f"shape=image;imageAspect=0;aspect=fixed;verticalLabelPosition=bottom;html=1;image=data:image/png,{b64};"
                cells.append(f'<mxCell id="{cid}" value="" style="{style}" vertex="1" parent="1"><mxGeometry x="{it["x"]:.1f}" y="{it["y"]:.1f}" width="{it["w"]:.1f}" height="{it["h"]:.1f}" as="geometry"/></mxCell>')
            elif t in ('arrow', 'line'):
                pts = it['pts'] if t == 'arrow' else [it['p1'], it['p2']]
                end = 'block' if t == 'arrow' and it['end'] else 'none'
                start = 'block' if t == 'arrow' and it['start'] else 'none'
                style = (f"endArrow={end};endFill=1;startArrow={start};startFill=1;html=1;rounded=1;edgeStyle=none;"
                         f"strokeColor={hexcol(it['stroke']) or '#000000'};strokeWidth={it['sw']};"
                         + (f"dashed=1;dashPattern={it['dash'].replace(',', ' ')};" if it['dash'] else ''))
                way = ''.join(f'<mxPoint x="{p[0]:.1f}" y="{p[1]:.1f}"/>' for p in pts[1:-1])
                cells.append(f'<mxCell id="{cid}" value="" style="{style}" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                             f'<mxPoint x="{pts[0][0]:.1f}" y="{pts[0][1]:.1f}" as="sourcePoint"/><mxPoint x="{pts[-1][0]:.1f}" y="{pts[-1][1]:.1f}" as="targetPoint"/>'
                             + (f'<Array as="points">{way}</Array>' if way else '') + '</mxGeometry></mxCell>')
        diagrams.append(f'<diagram id="{uuid.uuid4().hex[:20]}" name={quoteattr(title)}><mxGraphModel dx="1600" dy="930" grid="0" gridSize="10" guides="1" tooltips="1" connect="0" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{int(m['w'])}" pageHeight="{int(m['h'])}" math="0" shadow="0"><root>{"".join(cells)}</root></mxGraphModel></diagram>')
    xml = f'<mxfile host="Electron" agent="build.py" version="24.0.0">{"".join(diagrams)}</mxfile>'
    open(f'{OUT}/{NAME}.drawio', 'w', encoding='utf-8').write(xml)

# ---------------- Visio ----------------
K = 0.01  # inches per pixel (1600 px -> 16 in)

def vcell(n, v, f=None, u=None):
    return f"<Cell N='{n}' V='{v}'" + (f" F='{f}'" if f else '') + (f" U='{u}'" if u else '') + '/>'

def xf(v): return f'{v:.4f}'

def vsdx(tpl):
    work = os.path.join(BUILD, 'vsdx'); shutil.rmtree(work, ignore_errors=True); shutil.copytree(tpl, work)
    os.remove(os.path.join(work, 'docProps', 'thumbnail.emf'))
    rels = open(os.path.join(work, '_rels', '.rels')).read()
    rels = rels.replace('<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail" Target="docProps/thumbnail.emf"/>', '')
    open(os.path.join(work, '_rels', '.rels'), 'w').write(rels)
    os.makedirs(os.path.join(work, 'visio', 'media'), exist_ok=True)
    media_n = 0; page_entries = []; page_rels = []; ct_pages = []
    for pi, (st, title) in enumerate(PAGES, start=1):
        m = norm(json.load(open(f'{BUILD}/model-{st}.json')))
        W, H = m['w'] * K, m['h'] * K
        shapes = []; prels = []; sid = 1
        def pin(x, y, w, h):
            return (vcell('PinX', xf((x + w / 2) * K)) + vcell('PinY', xf(H - (y + h / 2) * K)) + vcell('Width', xf(max(w * K, 0.001))) +
                    vcell('Height', xf(max(h * K, 0.001))) + vcell('LocPinX', xf(max(w * K, 0.001) / 2), 'Width*0.5') + vcell('LocPinY', xf(max(h * K, 0.001) / 2), 'Height*0.5') + vcell('Angle', 0))
        for it in m['items']:
            t = it['t']
            if t == 'rect':
                fill = hexcol(it['fill']); stroke = hexcol(it['stroke'])
                c = pin(it['x'], it['y'], it['w'], it['h'])
                c += vcell('FillForegnd', fill or '#FFFFFF') + vcell('FillPattern', 1 if fill else 0)
                c += vcell('LineColor', stroke or '#000000') + vcell('LinePattern', (2 if it['dash'] else 1) if stroke else 0) + vcell('LineWeight', xf(it['sw'] * K))
                c += vcell('Rounding', xf(it['rx'] * K)) + vcell('ShdwPattern', 0)
                geo = ("<Section N='Geometry' IX='0'>" + vcell('NoFill', 0) + vcell('NoLine', 0) +
                       "<Row T='RelMoveTo' IX='1'><Cell N='X' V='0'/><Cell N='Y' V='0'/></Row><Row T='RelLineTo' IX='2'><Cell N='X' V='1'/><Cell N='Y' V='0'/></Row>"
                       "<Row T='RelLineTo' IX='3'><Cell N='X' V='1'/><Cell N='Y' V='1'/></Row><Row T='RelLineTo' IX='4'><Cell N='X' V='0'/><Cell N='Y' V='1'/></Row>"
                       "<Row T='RelLineTo' IX='5'><Cell N='X' V='0'/><Cell N='Y' V='0'/></Row></Section>")
                shapes.append(f"<Shape ID='{sid}' NameU='Box.{sid}' Name='Box.{sid}' Type='Shape' LineStyle='3' FillStyle='3' TextStyle='3'>{c}{geo}</Shape>")
            elif t == 'text':
                align = {'start': 0, 'middle': 1, 'end': 2}[it['anchor']]
                w = it['w'] * 1.15 + 6
                x = it['x'] - (0 if align == 0 else (w - it['w']) / 2 if align == 1 else w - it['w'])
                c = pin(x, it['y'], w, it['h']) + vcell('LinePattern', 0) + vcell('FillPattern', 0) + vcell('ShdwPattern', 0)
                c += vcell('VerticalAlign', 1) + vcell('LeftMargin', 0) + vcell('RightMargin', 0) + vcell('TopMargin', 0) + vcell('BottomMargin', 0)
                ch = (f"<Section N='Character'><Row IX='0'>{vcell('Font', 0)}{vcell('Color', hexcol(it['fill']) or '#000000')}"
                      f"{vcell('Size', xf(it['fs'] * K * 0.96), u='PT')}{vcell('Style', 1 if it['fw'] >= 700 else 0)}</Row></Section>")
                pa = f"<Section N='Paragraph'><Row IX='0'>{vcell('HorzAlign', align)}</Row></Section>"
                shapes.append(f"<Shape ID='{sid}' NameU='Text.{sid}' Name='Text.{sid}' Type='Shape' LineStyle='2' FillStyle='2' TextStyle='3'>{c}{ch}{pa}<Text>{escape(it['txt'])}</Text></Shape>")
            elif t in ('image', 'raster'):
                media_n += 1; mname = f'image{media_n}.png'
                shutil.copy(os.path.join(BUILD, it['opaque']) if it.get('opaque') else img_file(it), os.path.join(work, 'visio', 'media', mname))
                rid = f'rId{len(prels) + 1}'; prels.append((rid, mname))
                c = pin(it['x'], it['y'], it['w'], it['h'])
                c += vcell('ImgOffsetX', 0, 'ImgWidth*0') + vcell('ImgOffsetY', 0, 'ImgHeight*0')
                c += vcell('ImgWidth', xf(it['w'] * K), 'Width*1') + vcell('ImgHeight', xf(it['h'] * K), 'Height*1')
                c += vcell('LinePattern', 0) + vcell('LineWeight', 0) + vcell('LineColorTrans', 1) + vcell('FillPattern', 0) + vcell('ShdwPattern', 0)
                label = it.get('k') or 'logo'
                shapes.append(f"<Shape ID='{sid}' NameU='Logo {escape(label)}.{sid}' Name='Logo {escape(label)}.{sid}' Type='Foreign' LineStyle='2' FillStyle='2' TextStyle='3'>{c}"
                              f"<Section N='Geometry' IX='0'><Cell N='NoFill' V='1'/><Cell N='NoLine' V='1'/><Cell N='NoShow' V='0'/><Row T='RelMoveTo' IX='1'><Cell N='X' V='0'/><Cell N='Y' V='0'/></Row><Row T='RelLineTo' IX='2'><Cell N='X' V='1'/><Cell N='Y' V='0'/></Row><Row T='RelLineTo' IX='3'><Cell N='X' V='1'/><Cell N='Y' V='1'/></Row><Row T='RelLineTo' IX='4'><Cell N='X' V='0'/><Cell N='Y' V='1'/></Row><Row T='RelLineTo' IX='5'><Cell N='X' V='0'/><Cell N='Y' V='0'/></Row></Section>"
                              f"<ForeignData ForeignType='Bitmap' CompressionType='PNG'><Rel r:id='{rid}'/></ForeignData></Shape>")
            elif t in ('arrow', 'line'):
                pts = it['pts'] if t == 'arrow' else [it['p1'], it['p2']]
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                mnx, mxx, mny, mxy = min(xs), max(xs), min(ys), max(ys)
                c = pin(mnx, mny, mxx - mnx, mxy - mny)
                c += vcell('LineColor', hexcol(it['stroke']) or '#000000') + vcell('LineWeight', xf(it['sw'] * K)) + vcell('LinePattern', 2 if it['dash'] else 1)
                c += vcell('FillPattern', 0) + vcell('ShdwPattern', 0) + vcell('Rounding', xf(8 * K))
                if t == 'arrow':
                    c += vcell('EndArrow', 4 if it['end'] else 0) + vcell('BeginArrow', 4 if it['start'] else 0) + vcell('EndArrowSize', 1) + vcell('BeginArrowSize', 1)
                rows = ''.join(f"<Row T='{'MoveTo' if i == 0 else 'LineTo'}' IX='{i + 1}'><Cell N='X' V='{xf((p[0] - mnx) * K)}'/><Cell N='Y' V='{xf((mxy - p[1]) * K)}'/></Row>" for i, p in enumerate(pts))
                geo = f"<Section N='Geometry' IX='0'>{vcell('NoFill', 1)}{vcell('NoLine', 0)}{rows}</Section>"
                shapes.append(f"<Shape ID='{sid}' NameU='{'Arrow' if t == 'arrow' else 'Line'}.{sid}' Name='{'Arrow' if t == 'arrow' else 'Line'}.{sid}' Type='Shape' LineStyle='3' FillStyle='3' TextStyle='3'>{c}{geo}</Shape>")
            else:
                continue
            sid += 1
        page = ("<?xml version='1.0' encoding='utf-8' ?><PageContents xmlns='http://schemas.microsoft.com/office/visio/2012/main' "
                "xmlns:r='http://schemas.openxmlformats.org/officeDocument/2006/relationships' xml:space='preserve'><Shapes>" + ''.join(shapes) + '</Shapes></PageContents>')
        open(os.path.join(work, 'visio', 'pages', f'page{pi}.xml'), 'w', encoding='utf-8').write(page)
        r = ''.join(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/{mn}"/>' for rid, mn in prels)
        open(os.path.join(work, 'visio', 'pages', '_rels', f'page{pi}.xml.rels'), 'w').write(
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + r + '</Relationships>')
        page_entries.append(f"<Page ID='{pi - 1}' NameU={quoteattr(title)} Name={quoteattr(title)} ViewScale='-1' ViewCenterX='{xf(W / 2)}' ViewCenterY='{xf(H / 2)}'>"
                            f"<PageSheet LineStyle='0' FillStyle='0' TextStyle='0'>{vcell('PageWidth', xf(W))}{vcell('PageHeight', xf(H))}"
                            f"{vcell('PageScale', 1, u='IN')}{vcell('DrawingScale', 1, u='IN')}{vcell('DrawingSizeType', 0)}{vcell('DrawingScaleType', 0)}"
                            f"{vcell('PrintPageOrientation', 2)}</PageSheet><Rel r:id='rId{pi}'/></Page>")
        page_rels.append(f'<Relationship Id="rId{pi}" Type="http://schemas.microsoft.com/visio/2010/relationships/page" Target="page{pi}.xml"/>')
        ct_pages.append(f'<Override PartName="/visio/pages/page{pi}.xml" ContentType="application/vnd.ms-visio.page+xml"/>')
    open(os.path.join(work, 'visio', 'pages', 'pages.xml'), 'w', encoding='utf-8').write(
        "<?xml version='1.0' encoding='utf-8' ?><Pages xmlns='http://schemas.microsoft.com/office/visio/2012/main' xmlns:r='http://schemas.openxmlformats.org/officeDocument/2006/relationships' xml:space='preserve'>" + ''.join(page_entries) + '</Pages>')
    open(os.path.join(work, 'visio', 'pages', '_rels', 'pages.xml.rels'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + ''.join(page_rels) + '</Relationships>')
    ct = open(os.path.join(work, '[Content_Types].xml')).read()
    ct = ct.replace('<Override PartName="/visio/pages/page1.xml" ContentType="application/vnd.ms-visio.page+xml"/>', ''.join(ct_pages))
    ct = ct.replace('<Default Extension="emf" ContentType="image/x-emf"/>', '<Default Extension="emf" ContentType="image/x-emf"/><Default Extension="png" ContentType="image/png"/>')
    open(os.path.join(work, '[Content_Types].xml'), 'w').write(ct)
    app = open(os.path.join(work, 'docProps', 'app.xml')).read()
    app = app.replace('<vt:lpstr>Pages</vt:lpstr></vt:variant><vt:variant><vt:i4>1</vt:i4>', f'<vt:lpstr>Pages</vt:lpstr></vt:variant><vt:variant><vt:i4>{len(PAGES)}</vt:i4>')
    app = app.replace('<vt:vector size="2" baseType="lpstr"><vt:lpstr>Page-1</vt:lpstr>', f'<vt:vector size="{len(PAGES) + 1}" baseType="lpstr">' + ''.join(f'<vt:lpstr>{escape(t)}</vt:lpstr>' for _, t in PAGES))
    open(os.path.join(work, 'docProps', 'app.xml'), 'w').write(app)
    out = f'{OUT}/{NAME}.vsdx'
    if os.path.exists(out): os.remove(out)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        z.write(os.path.join(work, '[Content_Types].xml'), '[Content_Types].xml')
        for root, _, files in os.walk(work):
            for f in files:
                full = os.path.join(root, f); arc = os.path.relpath(full, work)
                if arc != '[Content_Types].xml': z.write(full, arc)

if __name__ == '__main__':
    drawio(); vsdx(sys.argv[1]); print('ok')
