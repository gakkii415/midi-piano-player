#!/usr/bin/env python3
"""Build a catalogue of directly downloadable, free piano MIDI sources.
Keep the actual MIDI on the provider; browsers fetch and cache it on-device.
"""
import json, re, unicodedata, urllib.request, urllib.error, concurrent.futures, struct, pathlib
BASE="https://huggingface.co/datasets/Hayeonbang/PIAST/resolve/main/piast_yt/"
CREDIT="PIAST (Bang et al., 2024) / CC BY-NC 4.0"
LICENSE="https://creativecommons.org/licenses/by-nc/4.0/"
ORIGIN="https://gakkii415.github.io"
# Selected song titles and alternative names. Exact title/artist checks avoid unrelated covers.
# The list is not a private listening history or ranking.
TARGETS=[
("kisshug","KissHug","aiko",["kisshug"],["aiko"]),
("melt-bitter","melt bitter","さとうもか",["melt bitter","メルトビター"],["さとうもか","moka sato"]),
("hadaka","裸の心","あいみょん",["裸の心","hadaka no kokoro","naked heart"],["あいみょん","aimyon"]),
("hanataba","ハナタバ","MIMI",["ハナタバ","hanataba"],["mimi"]),
("film","115万キロのフィルム","Official髭男dism",["115万キロのフィルム","115 man kiro no film","115 million kilometer film","115 man kiro no firumu"],["official","髭男","higedan"]),
("yoidore","酔いどれ知らず","Kanaria",["酔いどれ知らず","yoidore shirazu"],["kanaria"]),
("buriki","ブリキノダンス","日向電工",["ブリキノダンス","buriki no dance"],["日向電工","hinata denko"]),
("k","K","BUMP OF CHICKEN",["bump of chicken k","k bump of chicken"],["bump of chicken"]),
("kitchen","メランコリーキッチン","米津玄師",["メランコリーキッチン","melancholy kitchen"],["米津玄師","kenshi yonezu"]),
("amanojaku","天ノ弱","164",["天ノ弱","amanojaku"],["164"]),
("tenbyou","点描の唄","Mrs. GREEN APPLE",["点描の唄","tenbyou no uta","tenbyo no uta"],["mrs","green apple","ミセス"]),
("soranji","Soranji","Mrs. GREEN APPLE",["soranji"],["mrs","green apple","ミセス"]),
("walking","Walking with you","Novelbright",["walking with you"],["novelbright"]),
("aquarion","創聖のアクエリオン","AKINO",["創聖のアクエリオン"],["akino","aquarion"]),
("hanabi","花火","aiko",["花火","hanabi"],["aiko"]),
("tada","ただ君に晴れ","ヨルシカ",["ただ君に晴れ","tada kimi ni hare","tadakimi ni hare","just a sunny day for you","cloudless"],["ヨルシカ","yorushika"]),
("hana","花に亡霊","ヨルシカ",["花に亡霊","hana ni bourei","hana ni borei","ghost in a flower","ghost in the flower"],["ヨルシカ","yorushika"]),
("jbf","Just Be Friends","Dixie Flatline",["just be friends"],["dixie","luka","vocaloid","巡音"]),
("gips","ギブス","椎名林檎",["ギブス","gips","gibbs"],["椎名林檎","sheena ringo","shiina ringo"]),
("lilac","ライラック","Mrs. GREEN APPLE",["ライラック","lilac"],["mrs","green apple","ミセス"]),
("sekai","世界は恋に落ちている","CHiCO with HoneyWorks",["世界は恋に落ちている","sekai wa koi ni ochiteiru","sekai wa koi ni ochite iru","the world is falling in love"],["chico","honeyworks","ao haru ride"]),
("karakuri","からくりピエロ","40mP",["からくりピエロ","karakuri pierrot"],["40mp","40meter","40m","miku","初音"]),
("odoriko","踊り子","Vaundy",["踊り子","odoriko"],["vaundy"]),
("kabutomushi","カブトムシ","aiko",["カブトムシ","kabutomushi"],["aiko"]),
("beautiful-world","Beautiful World","宇多田ヒカル",["beautiful world"],["宇多田","utada","evangelion"]),
("shiawase","しわあわせ","Vaundy",["しわあわせ","shiawase"],["vaundy"]),
("world-is-mine","ワールドイズマイン","ryo",["ワールドイズマイン","world is mine"],["ryo","supercell","miku","初音"]),
("one-last-kiss","One Last Kiss","宇多田ヒカル",["one last kiss"],["utada","宇多田","evangelion"]),
("kataware","かたわれ時","RADWIMPS",["かたわれ時","片割れ時","kataware doki","kataware toki"],["radwimps","your name","kimi no na wa","君の名は"]),
("mitsuha","三葉のテーマ","RADWIMPS",["三葉のテーマ","mitsuha s theme","mitsuhas theme","mitsuha theme","theme of mitsuha"],["radwimps","your name","kimi no na wa","君の名は"]),
("date","デート","RADWIMPS",["date 2","date piano","デート"],["radwimps","your name","kimi no na wa","君の名は"]),
("surges","Surges","Orangestar",["surges"],["orangestar"]),
("rolling","ローリンガール","wowaka",["ローリンガール","rolling girl","rollin girl","rollingirl"],["wowaka","miku","初音"]),
("melt","メルト","ryo",["メルト","melt"],["ryo","supercell","miku","初音"]),
("merry","Merry Christmas Mr. Lawrence","坂本龍一",["merry christmas mr lawrence","戦場のメリークリスマス"],["sakamoto","坂本龍一"]),
("summer","Summer","久石譲",["summer"],["久石","hisaishi","kikujiro"]),
("calc","Calc.","ジミーサムP",["calc"],["jimmy","miku","初音","vocaloid"]),
("kagerou","カゲロウデイズ","じん",["カゲロウデイズ","kagerou days","kagerou daze"],["jin","じん","miku","初音"]),
("kokoroyohou","心予報","Eve",["心予報","kokoro yohou","heart forecast"],["eve"]),
("kickback","KICK BACK","米津玄師",["kick back","kickback"],["yonezu","米津","chainsaw man"]),
("grandescape","グランドエスケープ","RADWIMPS",["グランドエスケープ","grand escape"],["radwimps","weathering with you","天気の子"]),
("haru","春","久石譲",["spring"],["hisaishi"]),
]
def fetch(url):
    req=urllib.request.Request(url, headers={"User-Agent":"NoteLane/1.0 (public MIDI catalogue validation)", "Origin":ORIGIN})
    with urllib.request.urlopen(req,timeout=22) as f:
        return f.read(8*1024*1024),f.headers.get("Access-Control-Allow-Origin","")
def norm(x):
    return re.sub(r"[\W_]+","",unicodedata.normalize("NFKC",str(x)).lower(),flags=re.UNICODE)
def rows(obj, key=None):
    if isinstance(obj,dict):
        vid=next((str(obj[k]) for k in ("video_id","videoId","youtube_id","youtubeId","id") if k in obj and re.fullmatch(r"[A-Za-z0-9_-]{11}",str(obj[k]))),None)
        vid=vid or (key if isinstance(key,str) and re.fullmatch(r"[A-Za-z0-9_-]{11}",key) else None)
        title=next((v for k,v in obj.items() if "title" in k.lower() and isinstance(v,str)),None)
        if vid and title: yield vid,title,json.dumps(obj,ensure_ascii=False)
        for k,v in obj.items():
            if isinstance(v,(dict,list)): yield from rows(v,k)
            elif isinstance(v,str) and re.fullmatch(r"[A-Za-z0-9_-]{11}",str(k)): yield str(k),v,v
    elif isinstance(obj,list):
        for v in obj: yield from rows(v,key)
def validate_midi(blob):
    if len(blob)<30 or blob[:4]!=b"MThd": return False
    hlen,form,ntracks,div=struct.unpack_from(">IHHH",blob,4)
    if hlen<6 or form>1 or ntracks<1 or div==0 or div&32768:return False
    pos=8+hlen
    for _ in range(ntracks):
        if pos+8>len(blob) or blob[pos:pos+4]!=b"MTrk":return False
        pos+=8+struct.unpack_from(">I",blob,pos+4)[0]
        if pos>len(blob):return False
    return pos<=len(blob)
def check(url):
    try:
        data,cors=fetch(url)
        if not validate_midi(data): return False
        if cors not in ("*",ORIGIN):
            print("CORS not confirmed:",url,cors,flush=True)
            return False
        return True
    except Exception as e:
        print("MIDI unavailable:",url,str(e)[:120],flush=True)
        return False
def item(i,t,a,url,src,credit=CREDIT):
    return dict(id=i,title=t,artist=a,type="remote",desc="無料MIDI・ピアノ独奏",url=url,source=src,credit=credit,license=LICENSE)
direct={
"hana":item("hana","花に亡霊","ヨルシカ",BASE+"midi/soLq4DuKfDQ.mid","https://github.com/Hayeonbang/PIAST"),
"summer":item("summer","Summer","久石譲","https://huggingface.co/datasets/PianoVAM/PianoVAM_v1/resolve/main/MIDI/2024-09-05_20-46-25.mid","https://huggingface.co/datasets/PianoVAM/PianoVAM_v1", "PianoVAM v1.2 (Kim et al.) / CC BY-NC 4.0")
}
metadata={}
for f in ("youtube.json","yt_text.json"):
    try:
        b,_=fetch(BASE+f); d=json.loads(b)
        print("Metadata",f,type(d).__name__,len(d),flush=True)
        for v,t,s in rows(d):
            if v not in metadata: metadata[v]=(t,s)
        print("Parsed",len(metadata),"records",flush=True)
    except Exception as e: print("Metadata error",f,e,flush=True)
def choose(target):
    i,t,a,aliases,artists=target
    if i in direct and check(direct[i]["url"]):return direct[i]
    candidates=[]
    for vid,(title,body) in metadata.items():
        nt,nb=norm(title),norm(body)
        scores=[len(norm(alias)) for alias in aliases if len(norm(alias))>=3 and norm(alias) in nt]
        if not scores:continue
        artist_title=any(norm(art) in nt for art in artists)
        artist_body=any(norm(art) in nb for art in artists)
        # Require corroboration for common titles; distinctive Japanese/romanized aliases
        # can be recognized without an artist if the title is specific enough.
        distinctive=max(scores)>=9 or any(len(norm(alias))>=5 and re.search(r"[\u3040-\u9fff]",alias) and norm(alias) in nt for alias in aliases)
        if not (artist_title or artist_body or distinctive):continue
        if any(word in nt for word in ("mashup","medley","メドレー","tutorialpart","reaction","shortversion")):continue
        score=max(scores)+15*artist_title+6*artist_body+3*("piano" in nt or "ピアノ" in nt)
        candidates.append((score,vid,title))
    for score,vid,title in sorted(candidates,reverse=True)[:4]:
        url=BASE+"midi/"+vid+".mid"
        if check(url):
            print("MATCH",i,vid,title,flush=True)
            return item(i,t,a,url,"https://huggingface.co/datasets/Hayeonbang/PIAST")
    return None
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
    result=[x for x in ex.map(choose,TARGETS) if x]
if not result:raise SystemExit("No MIDI passed validation; existing catalogue retained.")
pathlib.Path("catalog.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("VALIDATED",len(result),[x["title"] for x in result],flush=True)
