from pathlib import Path
from datetime import date
import json,html,re
from urllib.parse import quote
ROOT=Path(__file__).resolve().parent.parent
DIST=ROOT/'dist'
SOURCE=json.loads((DIST/'tools.json').read_text())
E=lambda x:html.escape(str(x),quote=True)
GROUPS=[('imagen','Imagen & textura','Deformar, mezclar, romper y volver a mirar.'),('generativo','Código & sistemas','Patrones, reglas y resultados imprevisibles.'),('3d','Crear en 3D','Modelar formas, construir escenas y probar materiales.'),('captura','Captura & escaneo','Del mundo físico al digital.'),('ia','3D con IA','Formas a partir de texto o imágenes.'),('movimiento','Movimiento & sonido','Animar, seguir, comparar y escuchar imágenes.'),('tipo','Tipografía','Escalas, jerarquías y ritmo para trabajar con texto.'),('recursos','Recursos & más datita','Referencias, materiales y lugares para seguir buscando.')]
facets=[('access','Acceso','Todos'),('roles','Función','Todas'),('environment','Entorno','Todos'),('media','Trabaja con','Todos'),('connections','Programas / formatos','Todos')]
BAND='<div class="shader-band" aria-hidden="true"></div>'
FACE='''<svg class="paco-face" viewBox="0 0 8 8" shape-rendering="crispEdges" aria-hidden="true" focusable="false"><path fill="currentColor" d="M1 0h6v1H1z M0 1h8v1H0z M0 2h2v1H0z M3 2h2v1H3z M6 2h2v1H6z M0 3h8v1H0z M0 4h1v1H0z M2 4h4v1H2z M7 4h1v1H7z M0 5h2v1H0z M6 5h2v1H6z M0 6h8v1H0z M1 7h6v1H1z"/></svg>'''
favicon='<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,'+quote((DIST/'paco-face.svg').read_text(),safe='')+'">'
SITE_URL='https://pacosanx.github.io/dddp/'
LANGS={
 'es':{'code':'es-AR','path':'','name':'Español'},
 'en':{'code':'en','path':'en/','name':'English'},
}
FACET_FIELDS=['access','environment','roles','media']
missing=set()

def translator(lang):
 """Traduce textos del español; si falta una traducción, deja el español y lo avisa al final."""
 if lang=='es':return (lambda text:text),{}
 i18n=json.loads((ROOT/'scripts'/'i18n'/f'{lang}.json').read_text())
 strings={**i18n['interfaz'],**i18n['etiquetas'],**i18n['fichas']}
 def T(text):
  if not text:return text
  if text not in strings:missing.add((lang,text))
  return strings.get(text,text)
 T.strings=strings
 return T,i18n['busqueda']

def localize(tool,T,keywords):
 """Versión de una ficha para otro idioma, solo con los datos que usa la página."""
 words=keywords.get(tool['id'])
 if words is None:missing.add(('en',f'palabras de búsqueda de {tool["id"]} ({tool["name"]})'))
 return {
  **{k:tool[k] for k in ['id','url','category','connections','paco_favorite']},
  'name':T.strings.get(tool['name'],tool['name']),
  'description':T(tool['description']),'note':T(tool['note']),'price_note':T(tool['price_note']),
  'tags':'' if words else tool['tags'],
  'search_terms':[words] if words else tool.get('capabilities',[])+tool.get('search_terms',[]),
  'image':{'path':tool.get('image',{}).get('path',''),'label':T(tool.get('image',{}).get('label',''))},
  **{f:[T(v) for v in tool[f]] for f in FACET_FIELDS},
 }

def build(lang):
 config=LANGS[lang]
 other=LANGS['en' if lang=='es' else 'es']
 base='../' if config['path'] else ''
 T,keywords=translator(lang)
 D=SOURCE if lang=='es' else [localize(d,T,keywords) for d in SOURCE]
 asset=lambda path:path if not path or '://' in path else base+path
 values=lambda field:sorted({v for d in D for v in d[field]},key=lambda v:({T('Gratis'):0,T('Freemium'):1,T('Pago'):2}.get(v,5),v))
 def filter_menu(field,label,options):
  ident=f'filter-{field}'
  rows=''.join(f'<div class="filter-option" id="{ident}-option-{i}" role="option" data-value="{E(value)}" aria-selected="{str(i==0).lower()}"><span>{E(text)}</span><span class="filter-check" aria-hidden="true">✓</span></div>' for i,(value,text) in enumerate(options))
  return f'<div class="filter-field"><span id="{ident}-label">{E(T(label))}</span><button type="button" class="filter-trigger" id="{ident}" data-filter="{field}" value="" role="combobox" aria-expanded="false" aria-haspopup="listbox" aria-controls="{ident}-options" aria-labelledby="{ident}-label"><span class="filter-value">{E(options[0][1])}</span><svg aria-hidden="true" viewBox="0 0 16 16" fill="none"><path d="m4 6 4 4 4-4" stroke="currentColor" stroke-width="1.2"/></svg></button><div class="filter-options" id="{ident}-options" role="listbox" aria-labelledby="{ident}-label" hidden>{rows}</div></div>'
 selects=''.join(filter_menu(field,label,[('',T(all_label))]+[(v,v) for v in values(field)]) for field,label,all_label in facets)
 selects+=filter_menu('favorites','Favoritos de Paco',[('',T('Todas')),('only',T('Solo favoritos'))])
 nav='<button type="button" class="category-button active" data-category="" aria-pressed="true"><span>'+T('Todas las herramientas')+'</span><span data-count="">{{TOOL_COUNT}}</span></button>'+''.join(f'<button type="button" class="category-button" data-category="{ident}" aria-pressed="false"><span>{E(T(name))}</span><span data-count="{ident}">{sum(d["category"]==ident for d in D):02d}</span></button>' for ident,name,desc in GROUPS)
 sections=[]
 for i,(ident,name,desc) in enumerate(GROUPS,1):
  cards=[]
  for d in D:
   if d['category']!=ident:continue
   img=d.get('image',{})
   label=img.get('label') or T('Vista de la herramienta')
   picture=f'<a class="visual" href="{E(d["url"])}" target="_blank" rel="noopener noreferrer" aria-label="{E(T("Abrir {} en otra pestaña").format(d["name"]))}"><img src="{E(asset(img.get("path","")))}" alt="{E(label)}: {E(d["name"])}" width="960" height="540" loading="lazy" decoding="async"></a>'
   if d['id'] in ['tool-001','tool-002']:picture=picture.replace('loading="lazy"','loading="eager"')
   chips=''.join(f'<button type="button" class="tag" data-facet="{field}" data-value="{E(v)}" aria-label="{E(T("Filtrar por {}").format(v))}" title="{E(T("Buscar más herramientas con esta etiqueta"))}">{E(v)}</button>' for field in ['roles','media'] for v in d[field] if field!='media' or v not in [T('Código'),T('Web')])
   access_chips=''.join(f'<button type="button" class="tag access-tag" data-facet="access" data-value="{E(v)}" aria-label="{E(T("Filtrar por {}").format(v))}" title="{E(d["price_note"])}">{E(v)}</button>' for v in d['access'])
   connection_chips=''.join(f'<button type="button" class="tag" data-facet="connections" data-value="{E(v)}" aria-label="{E(T("Filtrar por {}").format(v))}">{E(v)}</button>' for v in d['connections'])
   domain=d['url'].split('/')[2].replace('www.','')
   note=f'<p class="note">{E(d["note"])}</p>' if d['note'] else ''
   cards.append(f'<article class="card" id="{E(d["id"])}" data-tool="{E(d["id"])}">{picture}<div class="card-content"><h3><a href="{E(d["url"])}" target="_blank" rel="noopener noreferrer">{E(d["name"])}</a></h3><p class="description">{E(d["description"])}</p><div class="tags">{chips}{connection_chips}</div>{note}<div class="card-meta"><div class="card-source"><span>{E(domain)}</span><span>{E(" · ".join(d["environment"]))}</span></div><div class="access-status">{access_chips}</div></div></div></article>')
   # Long titles wrap at natural boundaries, never force character overlap.
  sections.append(f'<section class="tool-section" data-section="{ident}" id="{ident}" aria-labelledby="title-{ident}">{BAND}<div class="section-heading"><div class="section-title"><span class="section-index">{i:02d}</span><h2 id="title-{ident}">{E(T(name))}</h2><span class="section-count" data-section-count="{ident}">{len(cards):02d}</span></div><p>{E(T(desc))}</p></div><div class="grid">'+''.join(cards)+'</div></section>')
 PAGE = ('''<!DOCTYPE html><html lang="{{LANG}}"><head><meta charset="utf-8"><script async src="https://www.googletagmanager.com/gtag/js?id=G-DHG6C3DRG4"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());(function(){try{var q=location.search;if(q.indexOf('ga_interno=1')>-1)localStorage.setItem('ga_interno','1');if(q.indexOf('ga_interno=0')>-1)localStorage.removeItem('ga_interno');}catch(e){}})();gtag('config','G-DHG6C3DRG4',(function(){try{if(localStorage.getItem('ga_interno')==='1')return{traffic_type:'internal'};}catch(e){}return{};})());</script><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#080808"><title>Datita digital de Paco</title><meta name="description" content="[[Herramientas de diseño experimental. Explorá {{TOOL_COUNT}} recursos de imagen, 3D, código y movimiento por categoría y etiquetas.]]">'''+favicon+'''{{ALTERNATES}}<link rel="preload" href="{{BASE}}fonts/satoshi-400.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{{BASE}}style.css"><script type="module" src="{{BASE}}app.mjs"></script></head><body><a class="skip" href="#explorar">[[Ir a las herramientas]]</a><header class="masthead"><div class="wordmark" aria-hidden="true"></div><span class="header-caption">[[Una colección de]]&nbsp;<a class="portfolio-link" href="https://pacosanx.github.io/portfolio-paco-sanchez/" target="_blank" rel="noopener noreferrer">@pacosanx</a></span><div class="header-nav"><a href="#recursos" class="header-link">[[Más datita]]</a><a href="{{OTHER_HREF}}" class="lang-link" lang="{{OTHER_LANG}}" hreflang="{{OTHER_LANG}}">{{OTHER_NAME}}</a></div></header><main id="top"><div class="intro"><h1>Datita digital de Paco'''+FACE+'''</h1><div class="intro-copy"><p>[[Herramientas, recursos y pequeños hallazgos para experimentar con diseño.]]</p><span>{{TOOL_COUNT}} [[enlaces]] / {{CATEGORY_COUNT}} [[categorías]]</span></div></div><section class="explore" id="explorar" aria-labelledby="explore-title"><div class="explore-heading"><h2 id="explore-title">[[Explorar]]</h2><p>[[Una categoría. Muchas maneras de encontrar.]]</p></div><div class="search-row"><label class="search-field"><span class="sr-only">[[Buscar herramientas]]</span><svg aria-hidden="true" viewBox="0 0 24 24" fill="none"><circle cx="10.5" cy="10.5" r="6.5" stroke="currentColor" stroke-width="1.5"/><path d="m15.5 15.5 5 5" stroke="currentColor" stroke-width="1.5"/></svg><input type="search" id="search" placeholder="[[Buscar una herramienta, una técnica, una etiqueta…]]" autocomplete="off"></label><button type="button" class="reset-button" id="reset">[[Limpiar filtros]]</button></div><div class="filter-grid">'''+selects+'''</div><div class="search-status"><p id="result-count" role="status" aria-live="polite" aria-atomic="true">{{TOOL_COUNT}} [[herramientas]]</p><div id="active-filters" class="active-filters" aria-label="[[Filtros activos]]"></div></div><details class="tag-guide"><summary>[[Cómo están organizadas las etiquetas]]</summary><div><p>[[<strong>Acceso:</strong> gratis, freemium (base gratis y extras de pago), pago. Describe el acceso, no la licencia comercial de los resultados.]]</p><p>[[<strong>Función:</strong> generador, editor, visor, efectos, captura, simulación, animación, código, IA, descarga, recursos, referencias, directorio y publicación.]]</p><p>[[<strong>Entorno y contenido:</strong> dónde se usa y con qué se trabaja: navegador o app; imagen, video, 3D, texto, sonido y código.]]</p><p>[[<strong>Programas / formatos:</strong> integraciones confirmadas, como Figma, y archivos que permiten conectar herramientas, como SVG u OBJ. Un formato compatible no implica un plugin nativo.]]</p><p>[[Podés combinar un valor de cada filtro. Última actualización de la colección: 06/10/2026. Cada ficha enlaza a sus condiciones de acceso.]]</p></div></details><noscript><p>[[Las herramientas están disponibles abajo. Activá JavaScript para usar la búsqueda y los filtros.]]</p></noscript></section><div class="workspace">'''+BAND+'''<aside class="index"><p class="index-label">[[CATEGORÍAS]]</p><nav aria-label="[[Filtrar por categoría]]">'''+nav+'''</nav></aside><div class="collection" id="collection">'''+BAND+'''<div class="empty" id="empty-state" hidden><h2>[[No encontramos esa combinación.]]</h2><p>[[Probá otra palabra o quitá alguno de los filtros.]]</p><button type="button" data-reset>[[Ver todas las herramientas]]</button></div>'''+''.join(sections)+'''</div></div><footer><span>Datita digital de Paco'''+FACE+'''</span><p>[[Herramientas ajenas. Curiosidad propia.]]</p><a href="#top">[[Volver arriba]]</a><div class="footer-meta"><span class="font-credit">[[Satoshi por]] <a href="https://www.fontshare.com/fonts/satoshi" target="_blank" rel="noopener noreferrer">Fontshare</a></span><span class="last-edited">[[Última edición:]] {{LAST_EDITED}}</span></div><span class="footer-credit">[[Una colección de]]&nbsp;<a class="portfolio-link" href="https://pacosanx.github.io/portfolio-paco-sanchez/" target="_blank" rel="noopener noreferrer">@pacosanx</a></span></footer></main><script id="tools-data" type="application/json">{{TOOLS_DATA}}</script></body></html>''')
 today=date.today()
 edited=today.strftime('%d/%m/%Y') if lang=='es' else f'{today:%B} {today.day}, {today.year}'
 alternates=''.join(f'<link rel="alternate" hreflang="{code}" href="{SITE_URL}{path}">' for code,path in [('es',''),('en','en/'),('x-default','')])
 page=re.sub(r'\[\[(.+?)\]\]',lambda m:T(m[1]),PAGE)
 for key,value in {'TOOL_COUNT':len(D),'CATEGORY_COUNT':len(GROUPS),'LAST_EDITED':edited,'LANG':config['code'],'BASE':base,'ALTERNATES':alternates,'OTHER_HREF':base+(other['path'] or ''),'OTHER_LANG':other['code'],'OTHER_NAME':other['name'],'TOOLS_DATA':json.dumps(D,ensure_ascii=False).replace('<','\\u003c')}.items():
  page=page.replace('{{'+key+'}}',str(value))
 target=DIST/config['path']/'index.html'
 target.parent.mkdir(exist_ok=True)
 target.write_text(page)
 print(f'{target.relative_to(ROOT)}: {len(D)} fichas generadas')

for lang in LANGS:build(lang)
for lang,text in sorted(missing):print(f'::warning::Falta traducir ({lang}): {text}')
