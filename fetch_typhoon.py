"""抓各模式的颱風路徑，整理成丸記／肉丸天書「天氣→颱風→數值預報」用的 models.json。
用法：python fetch_typhoon.py models.json                 （抓 NOAA 最新一輪，只留西北太平洋）
      python fetch_typhoon.py models.json --adeck 檔案 2026102400（從存檔取某一輪，做歷史回顧）
"""
import json,re,sys,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timedelta,timezone
BASE="https://nomads.ncep.noaa.gov/pub/data/nccf/com/ens_tracker/prod"
LIVE={"GEFS":("gefs",r"a[cp]\d\d"),"AIGEFS":("aigefs",r"a0\d\d"),"GFS":("gfs","avnx"),"AIGFS":("aigfs","agfs"),"CMCE":("cmce",r"c[cp]\d\d")}
TECH={"GEFS":r"A[CP]\d\d","CMCE":r"C[CP]\d\d","NAVGEM":r"N[CP]\d\d","CMC":"CMC","UKMET":"UKM"}
BASIN="WP"
def deg(s):
    v=int(s[:-1])/10
    return -v if s[-1] in "SW" else v
def parse(text,only=None,basin=BASIN):
    """回傳 {(颱風編號, 起報, 成員): {預報時數: [緯度, 經度, 風速 m/s]}}"""
    out={}
    for line in text.splitlines():
        r=[x.strip() for x in line.split(",")]
        if len(r)<9 or r[0]!=basin or (only and r[2]!=only):continue
        if not re.fullmatch(r"\d\d",r[1]) or not 1<=int(r[1])<=79:continue
        try:tau=int(r[5]);la=deg(r[6]);lo=deg(r[7])%360;w=round(int(r[8] or 0)*.5144)
        except (ValueError,IndexError):continue
        if la==0 or not 0<=tau<=168 or tau%6:continue
        out.setdefault((r[0]+r[1],r[2],r[4]),{}).setdefault(tau,[round(la,1),round(lo,1),w])
    return out
def pack(tracks):
    mem=[[[t]+p for t,p in sorted(d.items())] for _,d in sorted(tracks.items()) if len(d)>1]
    if not mem:return None
    mean=[]
    if len(mem)>1:
        for tau in range(0,169,6):
            v=[p for m in mem for p in m if p[0]==tau]
            if len(v)*2<len(mem):break
            mean.append([tau]+[round(sum(p[i] for p in v)/len(v),2) for i in(1,2)]+[round(sum(p[3] for p in v)/len(v))])
    return {"members":mem,"mean":mean}
def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"typhoon-track-fetch/1.0"}),timeout=30) as f:return f.read().decode("utf8","ignore")
        except Exception as e:
            if getattr(e,"code",0) in(403,404):return ""
            time.sleep(2*(i+1))
    raise RuntimeError("讀取失敗 "+url)
def live(basin=BASIN):
    storms={};now=datetime.now(timezone.utc);seen=0
    cyc=[now.replace(minute=0,second=0,microsecond=0)-timedelta(hours=now.hour%6+6*i) for i in range(5)]
    for model,(folder,pat) in LIVE.items():
        for c in cyc:
            url=f"{BASE}/{folder}.{c:%Y%m%d}/{c:%H}/tctrack/"
            names=sorted(set(re.findall(r'href="((?:%s)\.t\d\dz\.cyclone\.trackatcfunix)"'%pat,get(url))))
            need=1 if model in("GFS","AIGFS") else 18
            if len(names)<need:continue
            seen+=1
            with ThreadPoolExecutor(6) as ex:text="\n".join(ex.map(lambda n:get(url+n),names))
            by={}
            for (sid,base,tech),d in parse(text,basin=basin).items():by.setdefault((sid,base),{})[tech]=d
            for (sid,base),t in by.items():
                p=pack(t)
                if p:storms.setdefault(sid,{})[model]=dict(p,base=base)
            print(model,f"{c:%Y%m%d%H}",len(names),"檔",[k[0] for k in by])
            break
    if not seen:raise RuntimeError("沒有任何模式抓得到，保留舊檔")
    return storms
def adeck(path,base):
    data=parse(open(path,encoding="utf8",errors="ignore").read(),only=base);storms={}
    for model,pat in TECH.items():
        by={}
        for (sid,b,tech),d in data.items():
            if re.fullmatch(pat,tech):by.setdefault(sid,{})[tech]=d
        for sid,t in by.items():
            p=pack(t)
            if p:storms.setdefault(sid,{})[model]=dict(p,base=base)
    return storms
if __name__=="__main__":
    out=sys.argv[1];past=[]
    if "--adeck" in sys.argv:
        i=sys.argv.index("--adeck");past=[{"id":s+"-"+sys.argv[i+2],"models":m} for s,m in adeck(sys.argv[i+1],sys.argv[i+2]).items()];cur=[]
    else:
        try:past=json.load(open(out,encoding="utf8")).get("past",[])
        except FileNotFoundError:pass
        cur=[{"id":s,"models":m} for s,m in live(sys.argv[sys.argv.index("--basin")+1] if "--basin" in sys.argv else BASIN).items()]
    json.dump({"updated":datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),"storms":cur,"past":past},open(out,"w",encoding="utf8"),separators=(",",":"))
