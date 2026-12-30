import json
L={l["id"]:l for l in json.load(open("ep1/timeline.json"))["lines"]}; w=lambda i,k:L[i]["words"][min(k,len(L[i]["words"])-1)][1]; t=lambda i:L[i]["t0"]
c=[["pop",.3+i*.13,.8,(-.4,0,.4,-.2,.3)[i]] for i in range(5)]+[["stamp",w("n01",3)],["slide",2.0,1,.5]]
c+=[["paper",t("n02")-.06],["stamp",t("n02")+.2],["paper",t("n03")-.06],["car",t("n03"),.8]]+[["pop",w("n03",k)] for k in(1,3,5)]
c+=[["paper",t("n04")-.06],["slide",t("n04")+.75,1,.4],["slide",t("n04")+1.2],["stamp",t("n04")+2.55],["stamp",t("n04")+4.7]]
c+=[["paper",t("n05")-.06],["stamp",t("n05")+.35],["slide",t("n05")+1.15,1,.5]]+[["tick",w("n05",8)-.1+i*.05,1] for i in range(12)]+[["slide",w("n05",8)+.5],["stamp",w("n05",15)-.1]]
c+=[["paper",t("n06")-.06],["stamp",w("n06",12)-.1],["pop",t("n07")+.05],["slide",t("n07")+.7],["click",t("n07")+.3,.6],["pop",w("n07",2)],["click",w("n07",3)+.12,.6],["slide",w("n07",4)-.05]]
c+=[["paper",w("n07",7)-.1],["creak",w("n07",7)+1.3,1,.4]]+[["paper",t("n08")+i*.14,.7] for i in range(9)]+[["stamp",t("n08")+1.38]]
c+=[["press",t("n09")],["pop",t("n09")+.2],["paper",w("n09",5)-.15],["slide",w("n09",5)+.3],["pop",w("n09",8)],["snap",t("n10")-.02],["stamp",t("n10")]]
c+=[["paper",t("n11")-.06],["pop",t("n11")+.1],["stamp",w("n11",8)-.08],["paper",t("n12")-.06],["car",t("n12")-.1,.7],["stamp",w("n12",12)-.25]]
c+=[["pop",t("n13")+.1+i*.12,.8] for i in range(4)]+[["stamp",w("n13",6)],["paper",w("n13",9)-.1],["creak",w("n13",9),.9,.4],["slide",w("n13",9)+1.7,1.3,.5]]
c+=[["paper",t("n14")-.06],["night",t("n14")],["stamp",t("n14")+.5],["paper",t("n15")-.06],["slide",w("n15",8)-.6,1,.4],["stamp",w("n15",8)-.1],["paper",w("n15",14)-.1],["creak",w("n15",14)+1.1]]
c+=[["paper",t("n16")-.06],["slide",t("n16")+.4,1,.5],["click",t("n16")+1.68]]
json.dump(c,open("ep1/cues.json","w"))
# A minor, tiptoe feel; the tune stops for "it does", "Got you" and the last line
A=[[45+12,[60,64]],[57,[60,64]],[62,[62,65]],[52,[59,62]]]
json.dump({"bpm":116,"gain":.5,"prog":[[57,[60,64]],[57,[60,64]],[50,[62,65]],[52,[56,62]]],
 "mel":[[[0,69,.3],[1,72,.3],[1.5,71,.3],[2,69,.3],[3,64,.5]],[[0,69,.3],[1,72,.3],[2,76,.6]],[[0,74,.3],[1,72,.3],[1.5,74,.3],[2,77,.5],[3,74,.3]],[[0,76,.3],[1,71,.3],[2,68,.3],[3,64,.5]]],
 "stops":[[t("n08")+1.2,t("n09")],[t("n10")-.1,t("n11")],[w("n12",11),t("n13")],[t("n16")-.05,99]]},open("ep1/music.json","w"))
