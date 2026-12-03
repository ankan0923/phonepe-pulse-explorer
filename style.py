"""PhonePe-inspired colours, page CSS and chart styling."""
PURPLE, VIOLET, LAVENDER, TEAL, PINK = "#5F259F", "#8B5CF6", "#C4B5FD", "#34D399", "#F472B6"
SEQUENCE = [VIOLET, TEAL, PINK, "#FBBF24", "#60A5FA", LAVENDER]
RAMP = ["#4C1D95", PURPLE, VIOLET, "#A78BFA", "#DDD6FE"]

CSS = """
<style>
.stApp{background:radial-gradient(1100px 500px at 85% -10%,rgba(95,37,159,.35),transparent 60%),#0B0713}
header[data-testid="stHeader"]{background:transparent}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#2A0F52,#140A28);
  border-right:1px solid rgba(139,92,246,.35)}
h1,h2,h3{letter-spacing:-.01em}
.banner{display:flex;align-items:center;gap:14px;padding:16px 22px;margin-bottom:8px;
  border-radius:16px;background:linear-gradient(100deg,#5F259F,#7C3AED 60%,#4C1D95);
  box-shadow:0 0 28px rgba(124,58,237,.35)}
.banner b{font-size:22px;color:#fff}.banner span{color:#E9D5FF;font-size:14px}
div[data-testid="stMetric"]{background:linear-gradient(145deg,rgba(95,37,159,.38),rgba(27,18,53,.92));
  border:1px solid rgba(167,139,250,.45);border-radius:16px;padding:14px 16px;height:100%;
  box-shadow:0 0 16px rgba(139,92,246,.28),inset 0 0 18px rgba(139,92,246,.10);
  transition:box-shadow .25s,transform .25s}
div[data-testid="stMetric"]:hover{transform:translateY(-3px);
  box-shadow:0 0 28px rgba(139,92,246,.55),inset 0 0 18px rgba(139,92,246,.18)}
div[data-testid="stMetricLabel"] p{color:#C4B5FD;white-space:normal}
div[data-testid="stMetricValue"]{font-size:1.55rem;font-weight:700;color:#fff;
  text-shadow:0 0 12px rgba(167,139,250,.55)}
div[data-testid="stPlotlyChart"]{background:rgba(27,18,53,.6);border-radius:16px;
  border:1px solid rgba(139,92,246,.22);padding:6px;overflow:hidden}
/* sidebar page menu: plain list, highlighted current page */
section[data-testid="stSidebar"] div[data-testid="stElementContainer"]:has(.stButton){
  width:100%!important;margin-bottom:-.65rem}
section[data-testid="stSidebar"] .stButton,
section[data-testid="stSidebar"] .stButton button{width:100%}
section[data-testid="stSidebar"] .stButton button{justify-content:flex-start;text-align:left;
  background:transparent;border:0;border-radius:8px;min-height:2.3rem;padding:.35rem .75rem;
  color:#E9E3FF;box-shadow:none}
section[data-testid="stSidebar"] .stButton button div{justify-content:flex-start}
section[data-testid="stSidebar"] .stButton button:hover{background:rgba(255,255,255,.08);color:#fff}
section[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-primary"]{
  background:rgba(255,255,255,.16);color:#fff}
section[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-primary"] p{font-weight:700}
.nav-line{border:0;border-top:1px solid rgba(167,139,250,.35);margin:.9rem 0 .2rem}
@media (prefers-reduced-motion:reduce){div[data-testid="stMetric"]{transition:none}}
</style>
"""


def polish(fig, height):
    """One look for every chart."""
    fig.update_layout(
        template="plotly_dark", height=height, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=16, r=16, t=60, b=16),
        font=dict(color="#E9E3FF", size=13), title_font=dict(size=17, color="#FFFFFF"),
        hoverlabel=dict(bgcolor="#2A0F52", bordercolor=VIOLET, font=dict(color="#FFFFFF")),
        legend=dict(title_text="", orientation="h", y=-0.2), barcornerradius=8,
        coloraxis_showscale=False)
    fig.update_xaxes(gridcolor="rgba(167,139,250,.12)", zeroline=False, automargin=True)
    fig.update_yaxes(gridcolor="rgba(167,139,250,.12)", zeroline=False, automargin=True)
    fig.update_traces(marker=dict(line=dict(width=0)), selector=dict(type="bar"))
    fig.update_traces(marker=dict(line=dict(color="#140A28", width=3)),
                      textinfo="percent", selector=dict(type="pie"))
    fig.update_traces(marker=dict(cornerradius=6), selector=dict(type="treemap"))
    return fig
