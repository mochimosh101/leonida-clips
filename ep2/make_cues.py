import json
L={l["id"]:l for l in json.load(open("ep2/timeline.json"))["lines"]}; w=lambda i,k:L[i]["words"][min(k,len(L[i]["words"])-1)][1]; t=lambda i:L[i]["t0"]
c=[["pop",.45],["creak",1.0,1.1,.3],["stamp",w("n01",6)-.1],["paper",t("n02")-.06],["pop",t("n02")+.1],["pop",t("n02")+.7],["paper",t("n02")+1.4,.6]]
b=w("n03",9)-.1; c+=[["paper",t("n03")-.06],["slide",t("n03")+1.2]]+[["paper",b+.5+i*.16,.5] for i in range(7)]+[["stamp",w("n03",16)],["creak",w("n03",16)+.35,1.2]]
c+=[["pop",t("n04")+.45,1.3],["paper",t("n05")-.06],["slide",t("n05")+.1],["stamp",t("n05")+1.25],["pop",t("n05")+1.45]]+[["paper",w("n05",7)-.05+i*.14,.8] for i in range(4)]+[["slide",w("n05",7)+.8+i*.3,.7] for i in range(3)]
c+=[["paper",t("n06")-.06],["pop",w("n06",10)-.1],["stamp",w("n06",18)],["paper",t("n07")-.06]]+[["pop",w("n07",5)+i*.13,.7,(-.4,.3,-.1,.4,0)[i]] for i in range(5)]
c+=[["paper",t("n08")-.06],["slide",t("n08")+.3,.8],["slide",w("n08",10)-.1],["pop",w("n08",10)+.8]]
c+=[["paper",t("n09")-.06],["stamp",t("n09")+.05],["pop",w("n09",5)-.05],["pop",w("n09",5)+.1],["paper",t("n10")-.06],["pop",w("n10",4)-.1],["paper",t("n11")-.06],["creak",t("n11")+.1,.6],["stamp",w("n11",5)]]
c+=[["stamp",t("n12")],["paper",w("n12",3)-.1],["slide",w("n12",3)+.8],["paper",t("n13")-.06],["stamp",t("n13")+.3],["stamp",w("n13",5)]]+[["paper",t("n13")+.1+i*.14,.4] for i in range(14)]
c+=[["paper",w("n13",9)-.1],["press",w("n13",9),1.1],["press",w("n13",9)+1.5,.9]]+[["paper",t("n14")+i*.75] for i in range(4)]+[["stamp",w("n14",10)],["paper",t("n15")-.06],["creak",t("n15")+.5,.5],["paper",t("n16")-.06],["slide",t("n16")+.1],["pop",w("n16",6)-.1],["pop",w("n16",6)+.2],["pop",w("n16",6)+.4],["stamp",w("n16",11)]]
json.dump(c,open("ep2/cues.json","w"))
# D minor cafe waltz feel in four: stops on the bribe line
json.dump({"bpm":124,"gain":.5,"prog":[[50,[65,69]],[55,[62,70]],[57,[61,64]],[50,[65,69]]],
 "mel":[[[0,74,.3],[.5,76,.3],[1,77,.5],[2,76,.3],[2.5,74,.3],[3,69,.5]],[[0,70,.3],[1,74,.3],[1.5,79,.3],[2,77,.6]],[[0,76,.3],[.5,73,.3],[1,76,.3],[2,81,.5],[3,79,.3]],[[0,77,.3],[1,76,.3],[2,74,.8]]],
 "stops":[[t("n01")+3.0,t("n02")],[t("n11")-.1,t("n12")],[w("n14",10)-.1,t("n16")]]},open("ep2/music.json","w"))
