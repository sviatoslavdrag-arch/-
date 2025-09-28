import requests
from bs4 import BeautifulSoup
import concurrent.futures
from .util import clean_text, domain_from_url

def fetch_page(url, user_agent, proxy, timeout_http):
    headers={"User-Agent":user_agent,"Accept-Language":"ru,en;q=0.8"}
    proxies={"http":proxy,"https":proxy} if proxy else None
    r=requests.get(url, headers=headers, proxies=proxies, timeout=timeout_http)
    r.raise_for_status()
    soup=BeautifulSoup(r.text, 'lxml')
    for bad in soup(["script","style","nav","header","footer","noscript"]): bad.decompose()
    text=clean_text(soup.get_text(' ', strip=True))[:30000]
    title=soup.title.get_text(strip=True) if soup.title else url
    return title, text

def collect_sources(candidates, min_sources, user_agent, proxy, timeout_http, concurrency, blacklist, logger=None):
    seen=set(); queue=[]
    for c in candidates:
        url=c.get('url') or ''
        if not url: continue
        dom=domain_from_url(url)
        if any(bad in dom for bad in blacklist): continue
        if url in seen: continue
        seen.add(url); queue.append(c)
    results=[]; errors=[]
    def task(c):
        try:
            title,text=fetch_page(c['url'], user_agent, proxy, timeout_http)
            return {"title":title or c.get('title',''),"url":c['url'],"snippet":c.get('snippet',''),"text":text}
        except Exception as e:
            return {"error":str(e),"url":c['url']}
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as ex:
        futs=[ex.submit(task,c) for c in queue]
        for fut in concurrent.futures.as_completed(futs):
            r=fut.result()
            if 'error' in r:
                errors.append(r)
                if logger: logger.info(f"[fetch:ERR] {r['url']} :: {r['error']}")
            else:
                results.append(r)
                if logger: logger.info(f"[fetch:OK ] {r['url']} :: {len(r['text'])} chars")
            if len(results)>=min_sources: break
    return results, errors
