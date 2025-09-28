import os, json, re, datetime as dt, logging

def ensure_dirs(*paths):
    for p in paths:
        os.makedirs(p, exist_ok=True)

def load_settings(path='settings.json'):
    if os.path.exists(path):
        try:
            with open(path,'r',encoding='utf-8') as f:
                return json.load(f)
        except: pass
    return {"use_anticaptcha": False,"concurrency": 8,"timeout_http": 15,"timeout_parse": 10,"user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)","proxy": "","blacklist_domains": [],"output_dir": "./itog"}

def save_settings(data, path='settings.json'):
    with open(path,'w',encoding='utf-8') as f: json.dump(data,f,ensure_ascii=False,indent=2)

def now_stamp():
    return dt.datetime.now().strftime('%Y%m%d_%H%M%S')

def out_run_dirs(base_out, segment, topic, geo, pfrom, pto):
    ensure_dirs(base_out, './logs')
    run_id = now_stamp()
    out_dir = os.path.join(base_out, run_id + f'_{segment}_{topic}_{geo}_{pfrom}-{pto}')
    ensure_dirs(out_dir)
    return run_id, out_dir

def setup_logger(run_id):
    ensure_dirs('./logs')
    log_path = os.path.join('./logs', f'run_{run_id}.log')
    logger = logging.getLogger(run_id)
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
    fh = logging.FileHandler(log_path, encoding='utf-8')
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    logger.addHandler(sh)
    return logger, log_path

def clean_text(s):
    import re
    return re.sub(r'\s+',' ', s or '').strip()

def domain_from_url(url):
    try:
        import urllib.parse as up
        return up.urlparse(url).netloc.lower()
    except: return ''

def save_csv(path, rows, header):
    import csv
    with open(path,'w',encoding='utf-8',newline='') as f:
        w=csv.writer(f); w.writerow(header)
        for r in rows: w.writerow(r)
