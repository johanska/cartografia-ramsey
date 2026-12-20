"""Gráfico opcional del mapa publicado por ramsey.py; no modifica los cálculos."""
import argparse
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datos",type=Path,default=Path("resultados"))
    parser.add_argument("--out",type=Path,default=Path("resultados/mapa_objetivos.png"))
    args=parser.parse_args()
    with (args.datos/"mapa_objetivos.csv").open(encoding="utf-8") as f:
        rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
    summary=json.loads((args.datos/"resumen.json").read_text(encoding="utf-8"))
    witness=summary["testigo"]
    a,b=witness["antes"],witness["despues"]
    x=[r["vertices_fuera"] for r in rows];y=[r["exceso"] for r in rows]
    sizes=[35+1.5*r["patrones"] for r in rows]
    fig,axes=plt.subplots(1,2,figsize=(11,4.9),layout="constrained",width_ratios=[1,1.08])
    fig.suptitle("Cartografía de Ramsey · familia de 10 vértices",fontsize=16,fontweight="semibold")
    for ax in axes:
        ax.scatter(x,y,s=sizes,c="#a6c9e6",edgecolor="#285a85",linewidth=.9,zorder=3)
        ax.scatter([a["vertices_fuera"],b["vertices_fuera"]],[a["exceso"],b["exceso"]],
                   s=98,c=["#006ad4","#8b49ad"],edgecolor="white",linewidth=1,zorder=5)
        ax.set_xticks([0,5,10]);ax.set_xlim(-.6,11.2);ax.grid(axis="y",alpha=.20)
        ax.set_xlabel("Vértices que superan el límite")
        ax.set_ylabel("Suma de excesos")
        ax.spines[["top","right"]].set_visible(False)
    axes[0].set_title("512 patrones · 9 generadores",loc="left",fontsize=11)
    axes[0].set_ylim(-7,max(y)+14)
    axes[0].legend(handles=[
        Line2D([0],[0],marker="o",color="none",markerfacecolor="#a6c9e6",
               markeredgecolor="#285a85",label="Tamaño: frecuencia de patrones",markersize=9)],
        loc="upper left",frameon=False,fontsize=8)
    axes[1].set_title("Detalle del vecino 53 → 55",loc="left",fontsize=11)
    axes[1].set_ylim(0,60)
    axes[1].annotate("",xy=(b["vertices_fuera"],b["exceso"]),
        xytext=(a["vertices_fuera"],a["exceso"]),
        arrowprops={"arrowstyle":"->","color":"#374151","lw":1.5,"shrinkA":8,"shrinkB":8},zorder=4)
    axes[1].annotate("55 · 5 vértices / 25 exceso",xy=(5,25),xytext=(0.2,38),
        color="#703998",fontsize=9,arrowprops={"arrowstyle":"-","color":"#703998"})
    axes[1].annotate("53 · 10 vértices / 10 exceso",xy=(10,10),xytext=(1,3.8),
        color="#005bb7",fontsize=9,arrowprops={"arrowstyle":"-","color":"#005bb7"})
    fig.text(.5,-.025,"Umbral: cinco triángulos monocromáticos incidentes por vértice. Ejemplo didáctico; no representa toda la clase de grafos.",ha="center",fontsize=9,color="#454b55")
    args.out.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(args.out,dpi=180,bbox_inches="tight",facecolor="white")
    plt.close(fig)

if __name__=="__main__":
    main()
