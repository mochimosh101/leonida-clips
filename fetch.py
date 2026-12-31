"""Downloads the CC0 objects, surfaces and sky used by scene.py from Poly Haven into assets/."""
import json,os,sys,urllib.request,hashlib
from concurrent.futures import ThreadPoolExecutor
H={"User-Agent":"blender-scene-test"}
MODELS={k:"2k" for k in """electric_stove vintage_electric_kettle pot_enamel_01 tea_set_01 wooden_cutting_board croissant lemon food_apple_01 food_pears_asian_01
yellow_onion jug_01 wooden_spoon wooden_candlestick potted_plant_04 potted_plant_01 modern_ceiling_lamp_01 painted_wooden_cabinet wicker_basket_02 painted_wooden_chair_01
brass_pot_01 brass_pan_01 ceramic_vase_02 wine_bottles_01 fish_knife wooden_bowl_02 long_life_food food_lime_01 alarm_clock_01""".split()}
TEX=dict(wood_table_worn="2k",long_white_tiles="2k",plastered_wall="1k",old_linoleum_flooring_01="2k",blue_painted_planks="1k",rough_linen="1k",oak_veneer_01="1k")
HDR="qwantani_dusk_2_puresky"
def get(u):
    for i in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=90).read()
        except Exception as e: err=e
    raise err
def save(p,f):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True); b=get(f["url"]); assert hashlib.md5(b).hexdigest()==f["md5"],p; open(p,"wb").write(b)
J=[]
for m,r in MODELS.items():
    d=json.loads(get("https://api.polyhaven.com/files/"+m))["blend"]; f=d.get(r) or d["1k"]; f=f["blend"]; J.append((f"assets/{m}/{m}.blend",f)); J+=[(f"assets/{m}/{k}",v) for k,v in f["include"].items()]
for t,r in TEX.items():
    d=json.loads(get("https://api.polyhaven.com/files/"+t))
    for k in("Diffuse","Rough","Displacement"): J.append((f"assets/tex/{t}_{k}.jpg",d[k][r]["jpg"]))
J.append((f"assets/{HDR}.hdr",json.loads(get("https://api.polyhaven.com/files/"+HDR))["hdri"]["4k"]["hdr"]))
list(ThreadPoolExecutor(12).map(lambda a:save(*a),J)); print(len(J),"files")
