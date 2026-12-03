"""Hover map drawn in the browser (SVG + JavaScript), so the side panel follows the cursor."""
import json
import math
import re

# Approximate state centres (latitude, longitude), used when no boundary file is given.
CENTRES = {
    "Andaman and Nicobar Islands": (11.7, 92.7), "Andhra Pradesh": (15.9, 79.7),
    "Arunachal Pradesh": (28.2, 94.7), "Assam": (26.2, 92.9), "Bihar": (25.4, 85.6),
    "Chandigarh": (30.7, 76.8), "Chhattisgarh": (21.3, 81.9),
    "Dadra and Nagar Haveli and Daman and Diu": (20.3, 73.0), "Delhi": (28.65, 77.2),
    "Goa": (15.4, 74.0), "Gujarat": (22.6, 71.6), "Haryana": (29.2, 76.1),
    "Himachal Pradesh": (31.9, 77.2), "Jammu and Kashmir": (33.6, 75.0),
    "Jharkhand": (23.6, 85.3), "Karnataka": (14.8, 75.9), "Kerala": (10.4, 76.4),
    "Ladakh": (34.3, 77.6), "Lakshadweep": (10.6, 72.6), "Madhya Pradesh": (23.5, 78.4),
    "Maharashtra": (19.5, 75.9), "Manipur": (24.7, 93.9), "Meghalaya": (25.5, 91.3),
    "Mizoram": (23.3, 92.8), "Nagaland": (26.1, 94.5), "Odisha": (20.5, 84.4),
    "Puducherry": (11.9, 79.8), "Punjab": (31.0, 75.4), "Rajasthan": (26.6, 73.8),
    "Sikkim": (27.5, 88.5), "Tamil Nadu": (11.1, 78.4), "Telangana": (17.9, 79.2),
    "Tripura": (23.8, 91.7), "Uttar Pradesh": (27.0, 80.6), "Uttarakhand": (30.1, 79.2),
    "West Bengal": (23.3, 87.9),
}
CODES = dict(zip(CENTRES, "AN AP AR AS BR CH CG DD DL GA GJ HR HP JK JH KA KL LA LD MP MH MN ML MZ NL OD PY PB RJ SK TN TS TR UP UK WB".split()))
NAME_KEYS = ("ST_NM", "st_nm", "NAME_1", "state", "STATE", "name", "State_Name")
ALIASES = {
    "andamanandnicobar": "andamanandnicobarislands", "nctofdelhi": "delhi",
    "orissa": "odisha", "pondicherry": "puducherry", "uttaranchal": "uttarakhand",
    "dadraandnagarhaveli": "dadraandnagarhavelianddamananddiu",
    "damananddiu": "dadraandnagarhavelianddamananddiu",
}
W, H = 640, 700


def _key(name):
    k = re.sub(r"[^a-z]", "", str(name).lower().replace("&", "and"))
    return ALIASES.get(k, k)


def _xy(lon, lat):
    return (lon - 67.5) * 20.5 + 5, (37.8 - lat) * 21.5 + 5


def shapes_from_geojson(geo):
    """Return {state name: SVG path} for features that match a state in the data."""
    lookup = {_key(s): s for s in CENTRES}
    paths = {}
    for feature in geo.get("features", []):
        props = feature.get("properties", {})
        # try the usual name fields first, then any other text field
        names = [props[k] for k in NAME_KEYS if k in props]
        names += [v for v in props.values() if isinstance(v, str)]
        state = next((lookup[_key(n)] for n in names if _key(n) in lookup), None)
        geom = feature.get("geometry") or {}
        polys = geom.get("coordinates", [])
        if geom.get("type") == "Polygon":
            polys = [polys]
        elif geom.get("type") != "MultiPolygon":
            continue
        if not state:
            continue
        d = ""
        for poly in polys:
            for ring in poly:
                pts, last = [], None
                for lon, lat, *_ in ring:
                    x, y = _xy(lon, lat)
                    # drop points closer than half a pixel to keep the page light
                    if last is None or math.dist(last, (x, y)) > 0.5:
                        pts.append(f"{x:.1f},{y:.1f}")
                        last = (x, y)
                if len(pts) > 2:
                    d += "M" + "L".join(pts) + "Z"
        paths[state] = paths.get(state, "") + d
    return paths


def _colour(t):
    stops = [(43, 92, 128), (111, 191, 219), (244, 200, 92), (217, 72, 59)]
    i = min(int(t * 3), 2)
    f = t * 3 - i
    return "#%02x%02x%02x" % tuple(round(a + (b - a) * f) for a, b in zip(stops[i], stops[i + 1]))


def build_html(rows, metric_label, geo=None):
    """rows: list of dicts with state, value, fields [[label, text]], top [[district, text]]."""
    values = [r["value"] for r in rows if r["value"] > 0]
    lo, hi = (math.log(min(values)), math.log(max(values))) if values else (0, 1)
    paths = shapes_from_geojson(geo) if geo else {}
    items = []
    # big bubbles first so that small ones stay on top and can be hovered
    for r in sorted(rows, key=lambda r: -r["value"]):
        t = (math.log(r["value"]) - lo) / (hi - lo) if r["value"] > 0 and hi > lo else 0
        lat, lon = CENTRES[r["state"]]
        x, y = _xy(lon, lat)
        items.append({**r, "code": CODES[r["state"]], "colour": _colour(t), "x": round(x, 1), "y": round(y, 1),
                      "radius": round(7 + 17 * t, 1), "path": paths.get(r["state"])})
    payload = json.dumps(items).replace("<", "\\u003c")
    return (TEMPLATE.replace("__DATA__", payload).replace("__METRIC__", metric_label)
            .replace("__W__", str(W)).replace("__H__", str(H)))


TEMPLATE = """<!doctype html><meta charset="utf-8">
<style>
body{margin:0;background:#0B0713;color:#F4F1FF;font-family:Arial,sans-serif}
.wrap{display:flex;flex-wrap:wrap;gap:16px}
.map{flex:3 1 380px;min-width:0}
svg{width:100%;height:auto;max-height:690px}
.s{stroke:#F4F1FF;stroke-width:1;cursor:pointer}
.s:hover,.s.on,.s:focus{stroke:#fff;stroke-width:3;filter:brightness(1.2);outline:none}
.code{font-size:9px;font-weight:bold;text-anchor:middle;fill:#0B0713;pointer-events:none}
.panel{border:1px solid #6D3FC4;box-shadow:inset 0 0 22px rgba(139,92,246,.22);box-sizing:border-box;min-width:0;max-width:100%;flex:2 1 250px;background:#1B1235;border-radius:12px;padding:18px;align-self:flex-start}
h2{margin:0 0 12px;color:#C4B5FD;font-size:21px}
.k{font-size:12px;color:#BDB4DA;margin-top:10px}.v{font-size:19px;font-weight:bold}
table{width:100%;font-size:13px;border-collapse:collapse}td{padding:4px 0;border-top:1px solid #372a5e}
td+td{text-align:right;color:#C4B5FD}
.bar{height:9px;border-radius:5px;background:linear-gradient(90deg,#2b5c80,#6fbfdb,#f4c85c,#d9483b)}
.leg{display:flex;justify-content:space-between;font-size:11px;color:#BDB4DA}
</style>
<div class="wrap">
<div class="map"><svg viewBox="0 0 __W__ __H__" role="img" aria-label="India by state"></svg>
<div class="bar"></div><div class="leg"><span>Low</span><span>__METRIC__ (log scale)</span><span>High</span></div></div>
<div class="panel" aria-live="polite"></div>
</div>
<script>
const data=__DATA__, NS="http://www.w3.org/2000/svg";
const svg=document.querySelector("svg"), panel=document.querySelector(".panel");
function el(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e}
function table(rows){const t=el("table");rows.forEach(r=>{const tr=el("tr");r.forEach(c=>tr.append(el("td",c)));t.append(tr)});return t}
let current;
function show(d,node){
  if(current)current.classList.remove("on");current=node;node.classList.add("on");
  panel.replaceChildren(el("h2",d.state));
  d.fields.forEach(f=>panel.append(el("div",f[0],"k"),el("div",f[1],"v")));
  panel.append(el("div","Top districts by transactions","k"),table(d.top));
}
// shapes are drawn first so that bubbles and labels stay on top
const order=[...data].sort((a,b)=>(a.path?0:1)-(b.path?0:1));
const labels=[];
order.forEach(d=>{
  const node=document.createElementNS(NS,d.path?"path":"circle");
  if(d.path){node.setAttribute("d",d.path);node.setAttribute("fill-rule","evenodd")}
  else{node.setAttribute("cx",d.x);node.setAttribute("cy",d.y);node.setAttribute("r",d.radius)}
  node.setAttribute("fill",d.colour);node.setAttribute("class","s");node.setAttribute("tabindex","0");
  node.dataset.state=d.state;
  const title=document.createElementNS(NS,"title");title.textContent=d.state;node.append(title);
  ["mouseenter","focus","click"].forEach(ev=>node.addEventListener(ev,()=>show(d,node)));
  svg.append(node);
  const tag=document.createElementNS(NS,"text");
  tag.textContent=d.code;tag.setAttribute("x",d.x);tag.setAttribute("y",d.y+3);
  tag.setAttribute("class","code");
  if(d.path)labels.push(tag);else svg.append(tag);
  if(d===data[0])show(d,node);
});
labels.forEach(t=>svg.append(t));
</script>
"""
