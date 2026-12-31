"""Surfaces and sky for bus.py, CC0 from Poly Haven."""
import re
src=open("fetch.py").read(); src=re.sub(r'MODELS=\{.*?split\(\)\}','MODELS={}',src,flags=re.S); src=re.sub(r'TEX=dict\(.*?\)','TEX=dict(quatrefoil_jacquard_fabric="2k",rubber_tiles="2k",blue_metal_plate="2k",metal_plate="1k",painted_plaster_wall="1k",box_profile_metal_sheet="1k")',src); exec(src)
