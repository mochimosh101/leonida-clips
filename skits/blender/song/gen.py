import json,os,sys,time,glob,shutil,traceback
style=sys.argv[1]; ace=sys.argv[2]; out=sys.argv[3]
sys.path.insert(0,ace); here=os.path.dirname(os.path.abspath(__file__))
S=json.load(open(here+"/songs.json")); st=S["styles"][style]
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams,GenerationConfig,generate_music
d=AceStepHandler(); print(d.initialize_service(project_root=ace,config_path="acestep-v15-turbo",device="cpu",prefer_source="huggingface"))
l=LLMHandler()
from acestep.model_downloader import ensure_lm_model
print(ensure_lm_model("acestep-5Hz-lm-0.6B",ace+"/checkpoints"))
print(l.initialize(checkpoint_dir=ace+"/checkpoints",lm_model_path="acestep-5Hz-lm-0.6B",backend="pt",device="cpu"))
os.makedirs(out,exist_ok=True); ok=0
for seed in [int(q) for q in sys.argv[4:]]:
    t=time.time()
    p=GenerationParams(caption=st["caption"],lyrics=st.get("lyrics") or S["lyrics"],vocal_language="en",bpm=st["bpm"],keyscale=st["key"],timesignature="4",duration=st.get("duration",32),inference_steps=8,shift=3.0,seed=seed,thinking=True,use_cot_caption=False,use_cot_metas=False,use_cot_language=False)
    try:
        r=generate_music(d,l,p,GenerationConfig(batch_size=1,use_random_seed=False,seeds=[seed],audio_format="wav"),save_dir=out+"/tmp")
        print(style,seed,r.success,r.error,round(time.time()-t),"s",flush=True)
        if r.success: shutil.copy(r.audios[0]["path"],f"{out}/{style}-{seed}.wav"); ok+=1
    except Exception: traceback.print_exc()
shutil.rmtree(out+"/tmp",ignore_errors=True)
sys.exit(0 if ok else 1)
