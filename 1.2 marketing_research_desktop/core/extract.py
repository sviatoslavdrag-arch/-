import re
from collections import Counter

PRICE_RE=re.compile(r"(?:(?:от|до)\s*)?(\d[\d\s.,]{2,})(?:\s*(?:₽|руб\.?|р\.?))", re.IGNORECASE)

def find_prices(text):
    vals=[]
    for m in PRICE_RE.finditer(text):
        raw=m.group(1).replace(' ','').replace(',','.')
        try: vals.append(float(raw))
        except: pass
    return vals

def top_terms(texts, stop, n=50):
    STOP=set([w.strip().lower() for w in stop if w.strip()])
    words=[]
    for t in texts:
        ws=re.findall(r"[A-Za-zА-Яа-яёЁ0-9\-]{3,}", t.lower())
        words += [w for w in ws if w not in STOP]
    return Counter(words).most_common(n)

BRAND_CUES=["официальный сайт","магазин","отзывы","цена","доставка","купить","бренд","каталог","wildberries","ozon","я.маркет"]

def extract_competitors(items):
    out=[]
    for it in items:
        t=f"{it.get('title','')} {it.get('snippet','')} {it.get('text','')}".lower()
        hits=sum(cue in t for cue in BRAND_CUES)
        if hits>=2:
            out.append({"name": it.get('title','')[:120], "url": it.get('url','')})
    seen=set(); uniq=[]
    for o in out:
        k=o['name'].lower()
        if k in seen: continue
        seen.add(k); uniq.append(o)
    return uniq[:30]

CHANNEL_CUES={
    "Поиск/SEO":["поиск","seo","статья","вопрос","яндекс","google","органический трафик"],
    "Маркетплейсы":["wildberries","wb","ozon","я.маркет","ym","маркетплейс"],
    "Соцсети/Контент":["телеграм","tg","vk","вконтакте","instagram","tiktok","youtube","shorts","reels"],
    "Реклама":["реклама","контекст","баннер","cpc","cpm","таргет","рся"],
    "Оффлайн":["розница","офлайн","выставка","наружка","btl"]
}

def detect_channels(texts):
    T=" ".join(texts).lower(); agg={k:0 for k in CHANNEL_CUES}
    for ch,cues in CHANNEL_CUES.items():
        for c in cues:
            if c in T: agg[ch]+=1
    return agg

def quantiles(vals):
    if not vals: return None
    s=sorted(vals); n=len(s)
    def q(p):
        i=int(p*(n-1)); return s[i]
    return {"min":s[0],"q1":q(0.25),"median":q(0.5),"q3":q(0.75),"max":s[-1]}
