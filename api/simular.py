from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs
from html import escape
from itertools import product

ESTRATEGIAS = ('Mantener precios', 'Reducir precios')
CLAVES = ('mm', 'mr', 'rm', 'rr')
BASE = ((50000, 50000), (25000, 65000), (65000, 25000), (35000, 35000))


def analizar(pagos, a, b):
    """Enumera los cuatro escenarios, mejores respuestas y equilibrios puros."""
    filas = []
    for i, j in product(range(2), repeat=2):
        k = i * 2 + j
        ga, gb = pagos[k]
        mejor_a = ga >= pagos[(1-i)*2+j][0]
        mejor_b = gb >= pagos[i*2+(1-j)][1]
        filas.append(dict(i=i, j=j, a=ga, b=gb, total=ga+gb,
                          nash=mejor_a and mejor_b))
    total_max = max(f['total'] for f in filas)
    return dict(filas=filas, elegido=filas[a*2+b],
                nash=[f for f in filas if f['nash']],
                conjunto=[f for f in filas if f['total']==total_max],
                mejores_a=[f for f in filas if f['a']==max(x['a'] for x in filas)],
                mejores_b=[f for f in filas if f['b']==max(x['b'] for x in filas)])


def leer(datos):
    """Valida nombres, estrategias y ganancias enteras en pesos mexicanos."""
    nombres = [datos.get(k, [''])[0].strip() for k in ('empresa_a','empresa_b')]
    if any(not n or len(n)>60 for n in nombres):
        raise ValueError('Escribe dos nombres de empresa de 1 a 60 caracteres.')
    a, b = (int(datos.get(k,[''])[0]) for k in ('estrategia_a','estrategia_b'))
    if a not in (0,1) or b not in (0,1):
        raise ValueError('Selecciona estrategias válidas.')
    pagos = tuple(tuple(int(datos.get(f'{k}_{lado}',[''])[0]) for lado in ('a','b')) for k in CLAVES)
    if any(abs(v)>1000000000 for par in pagos for v in par):
        raise ValueError('Las ganancias deben estar entre -1,000,000,000 y 1,000,000,000.')
    return nombres, pagos, a, b


def dinero(v):
    return f'${v:,.0f}' if v>=0 else f'-${abs(v):,.0f}'




def render(nombres=('Empresa A','Empresa B'), pagos=BASE, a=0, b=0, error=''):
    """Genera la interfaz HTML y las gráficas con resultados calculados en Python."""
    na, nb = map(escape,nombres)
    def nombre_esc(f):
        return ("Ambas empresas mantienen sus precios", f"Solo {nb} reduce sus precios", f"Solo {na} reduce sus precios", "Ambas empresas reducen sus precios")[f["i"]*2+f["j"]]
    r = analizar(pagos,a,b)
    e = r['elegido']
    ganador = na if e['a']>e['b'] else nb if e['b']>e['a'] else 'Empate'
    def opciones(v):
        return ''.join(f'<option value="{i}" {"selected" if i==v else ""}>{s}</option>' for i,s in enumerate(ESTRATEGIAS))
    campos = ''.join(f'<tr><th scope="row">{nombre_esc(dict(i=i,j=j))}</th>'+''.join(f'<td><input aria-label="Ganancia {lado.upper()} {CLAVES[i*2+j]}" type="number" step="1" min="-1000000000" max="1000000000" required name="{CLAVES[i*2+j]}_{lado}" value="{pagos[i*2+j][k]}"></td>' for k,lado in enumerate(('a','b')))+'</tr>' for i,j in product(range(2),repeat=2))
    matriz = ''.join('<tr><th scope="row">'+ESTRATEGIAS[i]+'</th>'+''.join(f'<td class="{"chosen" if i==a and j==b else ""}">{dinero(pagos[i*2+j][0])} / {dinero(pagos[i*2+j][1])}{"<small>Equilibrio de Nash</small>" if r["filas"][i*2+j]["nash"] else ""}</td>' for j in range(2))+'</tr>' for i in range(2))
    tabla = ''.join(f'<tr class="{"chosen" if f==e else ""}"><td>{nombre_esc(f)}</td><td>{dinero(f["a"])}</td><td>{dinero(f["b"])}</td><td>{dinero(f["total"])}</td><td>{na if f["a"]>f["b"] else nb if f["b"]>f["a"] else "Empate"}</td></tr>' for f in r['filas'])
    escala = max(1,*(abs(v) for par in pagos for v in par))
    def barras(f):
        out=''
        for lado, color in [('a','blue'),('b','green')]:
            v=f[lado]; w=abs(v)/escala*50; left=50-w if v<0 else 50
            out+=f'<div class="barrow"><span>{na if lado=="a" else nb}</span><div class="track"><i class="{color}" style="left:{left:.3f}%;width:{w:.3f}%"></i></div><strong>{dinero(v)}</strong></div>'
        return f'<div class="chartitem"><b>{nombre_esc(f)}</b>{out}</div>'
    nash = '; '.join(nombre_esc(f) for f in r['nash']) or 'No existe equilibrio de Nash en estrategias puras.'
    conjunto = '; '.join(nombre_esc(f) for f in r['conjunto'])
    max_a = '; '.join(nombre_esc(f) for f in r['mejores_a'])
    max_b = '; '.join(nombre_esc(f) for f in r['mejores_b'])
    aviso = f'<p role="alert" class="error">{escape(error)}</p>' if error else ''
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Simulador de estrategias | Teoría de juegos</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#f3f6fb;color:#16243a;font:15px/1.55 system-ui,sans-serif}}header{{background:#122b49;color:white;padding:32px 5%}}header p{{margin:0;color:#b8d3e8}}h1{{font-size:clamp(25px,4vw,38px);margin:8px 0}}main{{max-width:1160px;margin:auto;padding:24px 18px 45px}}section{{background:white;border:1px solid #dce4ee;border-radius:14px;padding:22px;margin-bottom:18px}}h2{{font-size:20px;margin:0 0 10px}}h3{{font-size:15px;margin:12px 0 4px}}.cols,.kpis{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}}.kpis{{grid-template-columns:repeat(3,minmax(0,1fr));margin:15px 0}}.kpi{{background:#edf4fc;padding:16px;border-radius:10px;overflow-wrap:anywhere}}.kpi b{{display:block;font-size:23px}}label{{display:block;font-weight:650;margin:8px 0 4px}}input,select{{width:100%;padding:10px;border:1px solid #acbdcf;border-radius:7px;background:white;color:inherit;font:inherit}}table{{width:100%;border-collapse:collapse;text-align:left}}th,td{{padding:10px;border-bottom:1px solid #e0e7ef}}thead th{{background:#edf2f8}}td input{{min-width:105px}}.scroll{{overflow-x:auto}}.chosen{{background:#e0f3ef}}small{{display:block;color:#16634e}}button,.reset{{display:inline-block;border:0;border-radius:8px;padding:11px 18px;font:inherit;font-weight:700;cursor:pointer;text-decoration:none}}button{{background:#1b5ab2;color:white}}.reset{{color:#24527f;background:#e8eff8}}.actions{{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}}.barrow{{display:grid;grid-template-columns:minmax(65px, 22%) 1fr minmax(85px,auto);gap:8px;align-items:center;font-size:13px;margin:5px 0}}.track{{height:13px;position:relative;background:#edf1f6;border-radius:3px}}.track:before{{content:'';position:absolute;left:50%;height:100%;border-left:1px solid #75839a}}.track i{{position:absolute;height:100%;border-radius:3px}}.blue{{background:#2869c3}}.green{{background:#168369}}.chartitem{{margin:14px 0}}.note{{color:#4d6078;font-size:13px}}.error{{background:#fee3e3;padding:12px;color:#9d1c1c}}footer{{color:#64748b;text-align:center}}@media(max-width:650px){{.cols,.kpis{{grid-template-columns:1fr}}section{{padding:15px}}th,td{{padding:8px}}}}
    </style></head><body><header><p>SIMULACIÓN DE SISTEMAS · UNIDAD III · PROYECTO 3</p><h1>Simulador de estrategias empresariales</h1><p>Teoría de juegos | Decisiones de precios y ganancias en MXN</p></header><main>{aviso}
    <section><h2>01 · Configurar simulación</h2><form action="/api/simular" method="post"><div class="cols"><div><label for="ea">Empresa A</label><input id="ea" name="empresa_a" required maxlength="60" value="{na}"><label for="sa">Estrategia A</label><select id="sa" name="estrategia_a">{opciones(a)}</select></div><div><label for="eb">Empresa B</label><input id="eb" name="empresa_b" required maxlength="60" value="{nb}"><label for="sb">Estrategia B</label><select id="sb" name="estrategia_b">{opciones(b)}</select></div></div><h3>Ganancias por escenario</h3><p class="note">Introduce las ganancias hipotéticas de cada empresa para los cuatro escenarios. Los nombres se actualizan al simular. Los valores negativos representan pérdidas.</p><div class="scroll"><table><thead><tr><th>Escenario</th><th>Ganancia: {na}</th><th>Ganancia: {nb}</th></tr></thead><tbody>{campos}</tbody></table></div><div class="actions"><button type="submit">Simular y comparar</button><a class="reset" href="/">Restablecer ejemplo</a></div></form></section>
    <section><h2>02 · Resultado seleccionado</h2><p>{nombre_esc(e)}</p><div class="kpis"><div class="kpi">{na}<b>{dinero(e['a'])}</b></div><div class="kpi">{nb}<b>{dinero(e['b'])}</b></div><div class="kpi">Ganancia conjunta<b>{dinero(e['total'])}</b></div></div><p><strong>Mayor ganancia:</strong> {ganador}</p></section>
    <section><h2>03 · Matriz de pagos</h2><p class="note">Las filas representan a {na} y las columnas a {nb}. Cada celda muestra primero la ganancia de {na} y después la de {nb}. El color de fondo marca el escenario seleccionado.</p><div class="scroll"><table><thead><tr><th>{na} / {nb}</th><th>Mantener precios</th><th>Reducir precios</th></tr></thead><tbody>{matriz}</tbody></table></div></section>
    <section><h2>04 · Comparación de escenarios</h2><div class="scroll"><table><thead><tr><th>Escenario</th><th>{na}</th><th>{nb}</th><th>Total</th><th>Mayor ganancia</th></tr></thead><tbody>{tabla}</tbody></table></div><h3>Gráfica de ganancias</h3><p class="note">A = {na} (azul); B = {nb} (verde). El centro es cero; pérdidas a la izquierda, ganancias a la derecha. Escala común: ±{dinero(escala)}.</p>{''.join(barras(f) for f in r['filas'])}</section>
    <section><h2>05 · Análisis estratégico</h2><h3>Equilibrio de Nash (estrategias puras)</h3><p>{nash}</p><p class="note">En un equilibrio, ninguna empresa puede ganar más cambiando su decisión mientras la otra conserva la suya.</p><h3>Mayor ganancia conjunta</h3><p>{conjunto} — {dinero(r['conjunto'][0]['total'])}</p><h3>Mayor ganancia individual posible</h3><p>{na}: {max_a} ({dinero(r['mejores_a'][0]['a'])}).<br>{nb}: {max_b} ({dinero(r['mejores_b'][0]['b'])}).</p><p class="note">La mejor suma no necesariamente es estable, ni la máxima ganancia individual está garantizada: depende de la decisión rival. El modelo usa pagos hipotéticos; no recomienda coordinar precios entre competidores.</p></section><footer>Ingeniería en Sistemas Computacionales · Modelo determinista de cuatro escenarios</footer></main></body></html>'''


class handler(BaseHTTPRequestHandler):
    def responder(self, contenido, estado=200):
        cuerpo=contenido.encode('utf-8')
        self.send_response(estado)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(cuerpo)))
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        self.responder(render())

    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=16384:
                raise ValueError('Solicitud inválida.')
            datos=parse_qs(self.rfile.read(n).decode('utf-8'),keep_blank_values=True)
            nombres,pagos,a,b=leer(datos)
        except (ValueError,UnicodeError):
            self.responder(render(error='Datos inválidos. Revisa los nombres, estrategias y ganancias enteras. Se restableció el ejemplo.'),400)
            return
        self.responder(render(nombres,pagos,a,b))


# Ejecución local opcional, sin instalar bibliotecas.
if __name__=='__main__':
    from http.server import HTTPServer
    HTTPServer(('127.0.0.1',8000),handler).serve_forever()
