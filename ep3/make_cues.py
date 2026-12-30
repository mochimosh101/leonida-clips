import json
L={l["id"]:l for l in json.load(open("ep3/timeline.json"))["lines"]}; w=lambda i,k:L[i]["words"][min(k,len(L[i]["words"])-1)][1]; t=lambda i:L[i]["t0"]
c=[["pop",.05+i*.16,.9,(-.4,.4,-.5,0,.5)[i]] for i in range(5)]+[["stamp",w("n01",9)-.1],["paper",t("n02")-.06],["pop",t("n02")+.1]]
c+=[["paper",t("n03")-.06],["pop",t("n03")+.1],["pop",t("n03")+.6]]+[["tick",t("n03")+.4+i*.33,.9] for i in range(9)]+[["pop",w("n03",13)-.1,1.2],["paper",t("n04")-.06],["stamp",w("n04",10)-.1],["paper",t("n05")-.06],["stamp",t("n05")+1.05]]
c+=[["paper",t("n06")-.06],["stamp",t("n06")+.5,.8]]+[["click",w("n06",9)+i*.16,1.2] for i in range(3)]+[["slide",w("n06",k)-.3,.8] for k in(7,10,12)]
c+=[["paper",t("n07")-.06],["car",t("n07")-.1,.5]]+[["pop",w("n07",5)-.1+i*.07,.6,(-.4,0,.4)[i%3]] for i in range(12)]+[["pop",t("n08")+i*.05,.6,(-.4,0,.4)[i%3]] for i in range(12)]+[["pop",w("n08",6)-.1+i*.05,.6,(.4,0,-.4)[i%3]] for i in range(12)]+[["stamp",t("n08")+.1],["stamp",w("n08",6)]]
c+=[["paper",t("n09")-.06],["creak",t("n09")+.2,1.2],["stamp",t("n09")+.9],["paper",w("n09",6)-.1],["slide",w("n09",6)+.1,1.2],["stamp",w("n09",12)]]
c+=[["paper",t("n10")-.06],["stamp",t("n10")+.3],["press",w("n10",5)-.1,.8],["pop",w("n10",5)+.4],["stamp",w("n10",14)+.5],["press",w("n10",14)+.1,.8]]
c+=[["paper",t("n11")-.06]]+[["pop",t("n11")+.3+i*.35] for i in range(3)]+[["paper",t("n12")-.06],["slide",t("n12")+.9],["stamp",w("n12",8)],["paper",t("n13")-.06],["snap",w("n13",4)-.05,.6],["paper",t("n14")-.06]]+[["tick",t("n14")+i*.12,1.3] for i in range(15)]
c+=[["paper",t("n15")-.06],["paper",w("n15",2)-.1]]+[["paper",w("n15",2)+i*.13,.35,(-.4,.4)[i%2]] for i in range(32)]+[["stamp",w("n15",10)+.1],["pop",w("n15",14)-.1]]
c+=[["paper",t("n16")-.06],["stamp",t("n16")+.1]]+[["paper",t("n16")+.2+i*.09,.5] for i in range(13)]+[["paper",w("n16",7)-.1],["stamp",w("n16",12)],["pop",w("n16",12)+.4]]
json.dump(c,open("ep3/cues.json","w"))
# G minor, a bouncing street march; stops on "she didn't order any", the reward and "He didn't"
json.dump({"bpm":132,"gain":.5,"prog":[[55,[62,67]],[55,[62,70]],[60,[63,67]],[50,[60,66]]],
 "mel":[[[0,79,.25],[.5,79,.2],[1,82,.3],[2,79,.3],[3,74,.4]],[[0,79,.25],[1,82,.25],[1.5,84,.25],[2,86,.6]],[[0,84,.25],[.5,82,.25],[1,79,.3],[2,75,.3],[3,79,.4]],[[0,78,.3],[1,81,.3],[2,74,.6],[3,78,.3]]],
 "stops":[[t("n02")-.1,t("n03")],[w("n13",4)-.1,t("n14")],[t("n15")-.1,w("n15",2)],[w("n16",12)-.1,99]]},open("ep3/music.json","w"))
