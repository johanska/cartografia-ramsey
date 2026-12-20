"""Cartografía didáctica, exacta, de dos colores en grafos pequeños.

La familia y los criterios se definen en este ejemplo. No se usa código
o datos de investigación reservados ni se pretende resolver casos abiertos.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import argparse
import csv
import json
from math import comb

def aristas(n):
    return tuple(combinations(range(n),2))

def contar(n,rojas):
    """Triángulos monocromáticos e incidencias por vértice, color rojo o azul."""
    if type(n) is not int or n<1:
        raise ValueError("n debe ser positivo.")
    rojas=frozenset(rojas)
    if not rojas<=set(aristas(n)):
        raise ValueError("Solo se admiten pares (i,j) con 0 <= i < j < n.")
    incidencias=[0]*n
    red=blue=0
    for a,b,c in combinations(range(n),3):
        q=sum(e in rojas for e in ((a,b),(a,c),(b,c)))
        if q==3 or q==0:
            red+=q==3
            blue+=q==0
            incidencias[a]+=1;incidencias[b]+=1;incidencias[c]+=1
    return red,blue,tuple(incidencias)

def barrido_completo(n):
    """Recorre todos los grafos etiquetados de n <= 6 (sin reducir por simetría)."""
    if type(n) is not int or not 1<=n<=6:
        raise ValueError("La enumeración total se limita a 1..6 vértices.")
    es=aristas(n)
    bit={e:1<<i for i,e in enumerate(es)}
    triangulos=[sum(bit[e] for e in combinations(t,2)) for t in combinations(range(n),3)]
    hist=Counter()
    for mask in range(1<<len(es)):
        mono=sum(mask&t in (0,t) for t in triangulos)
        hist[mono]+=1
    return {"n":n,"configuraciones":1<<len(es),
            "sin_triangulos_monocromaticos":hist.get(0,0),
            "minimo":min(hist),"histograma":dict(sorted(hist.items()))}

def generadores(m):
    """Dos órbitas U,V de Z_m: saltos intraórbita no orientados y offsets cruzados."""
    if type(m) is not int or not 2<=m<=6:
        raise ValueError("Este laboratorio usa m entre 2 y 6.")
    return [(grupo,d) for grupo in ("U","V") for d in range(1,m//2+1)]+[
        ("UV",d) for d in range(m)]

def bicirculante(m,mask):
    gs=generadores(m)
    if type(mask) is not int or not 0<=mask<1<<len(gs):
        raise ValueError("Máscara fuera de rango.")
    out=set()
    for k,(g,d) in enumerate(gs):
        if not (mask>>k)&1: continue
        if g=="UV":
            out.update((i,m+(i+d)%m) for i in range(m))
        else:
            o=0 if g=="U" else m
            out.update(tuple(sorted((o+i,o+(i+d)%m))) for i in range(m))
    return frozenset(out)

def objetivos(incidencias,cap):
    if type(cap) is not int or cap<0:
        raise ValueError("El umbral local debe ser un entero no negativo.")
    return sum(v>cap for v in incidencias),sum(max(0,v-cap) for v in incidencias)

def cartografia(m=5,cap=5):
    """Todos los patrones y sus dos objetivos para la familia declarada."""
    gs=generadores(m)
    rows=[]
    for mask in range(1<<len(gs)):
        r,b,v=contar(2*m,bicirculante(m,mask))
        f,e=objetivos(v,cap)
        rows.append({"mask":mask,"rojos":r,"azules":b,"mono":r+b,
                     "incidencia_U":v[0],"incidencia_V":v[m],
                     "vertices_fuera":f,"exceso":e})
    return rows

def vecinos(mask,bits):
    return tuple(mask^(1<<k) for k in range(bits))

def testigo(rows,bits):
    """Busca un vecino dirigido con menos vértices fuera pero más exceso."""
    for a in rows:
        for j in vecinos(a["mask"],bits):
            b=rows[j]
            if b["vertices_fuera"]<a["vertices_fuera"] and b["exceso"]>a["exceso"]:
                return a.copy(),b.copy()
    return None

def frente(rows):
    pairs=sorted({(r["vertices_fuera"],r["exceso"]) for r in rows})
    return [p for p in pairs if not any(q!=p and q[0]<=p[0] and q[1]<=p[1] for q in pairs)]

def informe():
    m,cap=5,5
    rows=cartografia(m,cap)
    gs=generadores(m)
    a,b=testigo(rows,len(gs))
    return rows,{"ramsey_3_3":[barrido_completo(5),barrido_completo(6)],
       "familia":{"m":m,"n":2*m,"cap":cap,
                  "generadores":gs,"patrones":len(rows),
                  "aristas_mapa_local":len(rows)*len(gs)//2,
                  "minimo_triangulos_mono":min(r["mono"] for r in rows),
                  "frente_objetivos":frente(rows)},
       "testigo":{"antes":a,"despues":b,
                   "generador_cambiado":gs[(a["mask"]^b["mask"]).bit_length()-1],
                   "aristas_rojas_antes":sorted(bicirculante(m,a["mask"])),
                   "aristas_rojas_despues":sorted(bicirculante(m,b["mask"]))}}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=Path("resultados"))
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    rows,summary=informe()
    with (args.out/"patrones.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
    joint=Counter((r["vertices_fuera"],r["exceso"]) for r in rows)
    with (args.out/"mapa_objetivos.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["vertices_fuera","exceso","patrones"])
        writer.writerows((v,e,n) for (v,e),n in sorted(joint.items()))
    payload=json.dumps(summary,ensure_ascii=False,indent=2)+"\n"
    (args.out/"resumen.json").write_text(payload,encoding="utf-8")
    print(payload,end="")

if __name__=="__main__":
    main()
