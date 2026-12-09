"""Estilo común de las figuras de la memoria de cálculo.

Todas las figuras salen con el mismo ancho (16 cm), la misma letra (8 pt) y la misma resolución, para
que al insertarlas en el documento el texto tenga el mismo tamaño en todas. Los paneles se rotulan
(a), (b), (c) en la esquina superior izquierda, por fuera del área de datos, y los números llevan
coma decimal.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

ANCHO_CM = 16.0
DPI = 300
MESES = ["Set", "Oct", "Nov", "Dic", "Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago"]
C_OBS, C_SIM = "#222222", "#1f6fb4"


def aplicar():
    """Parámetros de matplotlib comunes a todas las figuras."""
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8,
        "axes.labelsize": 8,
        "axes.titlesize": 8,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "legend.fontsize": 7,
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.minor.width": 0.4,
        "ytick.minor.width": 0.4,
        "xtick.major.size": 3,
        "ytick.major.size": 3,
        "lines.linewidth": 0.9,
        "legend.frameon": False,
        "legend.handlelength": 1.6,
        "legend.borderaxespad": 0.4,
        "savefig.dpi": DPI,
        "figure.dpi": DPI,
        "figure.constrained_layout.use": True,
        "figure.constrained_layout.h_pad": 0.06,
        "figure.constrained_layout.w_pad": 0.06,
        "figure.constrained_layout.hspace": 0.04,
        "figure.constrained_layout.wspace": 0.04,
    })


def figura(alto_cm, **kw):
    """Figura de ancho fijo y alto dado en cm."""
    aplicar()
    return plt.figure(figsize=(ANCHO_CM / 2.54, alto_cm / 2.54), **kw)


def coma(valor, decimales=1):
    """Número con coma decimal."""
    return f"{valor:.{decimales}f}".replace(".", ",")


def eje_coma(eje, decimales=None):
    """Etiquetas del eje con coma decimal; sin decimales sobrantes si decimales es None."""
    def fmt(v, _pos=None):
        if decimales is not None:
            return coma(v, decimales)
        texto = f"{v:g}"
        return texto.replace(".", ",")
    eje.set_major_formatter(FuncFormatter(fmt))


def eje_log_plano(eje):
    """Eje logarítmico con números corrientes (0,1; 1; 10; 100) en lugar de potencias de diez."""
    eje.set_major_formatter(FuncFormatter(lambda v, _p: f"{v:g}".replace(".", ",")))


def rotular(ejes, etiquetas=None):
    """Rótulos (a), (b)... en la esquina superior izquierda de cada panel, por fuera del área de datos."""
    etiquetas = etiquetas or [f"({chr(97 + i)})" for i in range(len(ejes))]
    for ax, t in zip(ejes, etiquetas):
        ax.annotate(t, xy=(0, 1), xycoords="axes fraction", xytext=(0, 4), textcoords="offset points",
                    ha="left", va="bottom", fontsize=8, fontweight="bold")


def guardar(fig, ruta):
    """Guarda con un margen fino y cierra la figura."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ruta, dpi=DPI, bbox_inches="tight", pad_inches=0.03, facecolor="white")
    plt.close(fig)
