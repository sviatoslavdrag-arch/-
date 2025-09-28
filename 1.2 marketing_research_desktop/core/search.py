from duckduckgo_search import DDGS

def build_queries(segment, topic, geo, pfrom, pto):
    base=[f"{segment} {topic} {geo} market size {pfrom}-{pto}",f"{topic} {geo} обзор цены отзывы {pfrom}",f"{topic} цена от доставка магазин {geo}",f"{topic} trend {pfrom} {pto} filetype:pdf",f"{topic} рынок {geo} site:ru",f"intitle:{topic} {geo} filetype:pdf",f"{topic} маркетплейс Ozon WB {geo}"]
    # unique preserve order
    out=[]
    [out.append(x) for x in base if x not in out]
    return out

def web_search(queries, max_results=30):
    out=[]
    with DDGS() as ddgs:
        for q in queries:
            for r in ddgs.text(q, max_results=max_results):
                out.append({"title": r.get("title") or "","url": r.get("href") or r.get("url"),"snippet": r.get("body") or r.get("snippet") or ""})
    return out
