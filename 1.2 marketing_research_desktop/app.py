import os, threading, datetime as dt
import PySimpleGUI as sg
from core.util import load_settings, save_settings, out_run_dirs, setup_logger, save_csv
from core.search import build_queries, web_search
from core.fetch import collect_sources
from core.analyze import build_sections
from core.render import render_markdown_j2, save_txt, save_pdf

sg.theme('SystemDefault')

def main():
    settings=load_settings()
    research_col=[[sg.Text('Сегмент/отрасль'), sg.Input(key='-SEG-', size=(40,1), default_text='E-com')],
        [sg.Text('Тема/объект'), sg.Input(key='-TOPIC-', size=(40,1), default_text='кофейные зерна')],
        [sg.Text('Общее описание/цель'), sg.Multiline(key='-GOAL-', size=(60,3))],
        [sg.Text('Уточняющие детали'), sg.Multiline(key='-DETAILS-', size=(60,3))],
        [sg.Text('Гео'), sg.Input(key='-GEO-', size=(20,1), default_text='Россия')],
        [sg.Text('Период от'), sg.Input(key='-PFROM-', size=(8,1), default_text='2023'), sg.Text('до'), sg.Input(key='-PTO-', size=(8,1), default_text='2025')],
        [sg.Text('Мин. число источников'), sg.Input(key='-MIN-', size=(8,1), default_text='30')],
        [sg.Frame('Модули анализа', [[sg.Checkbox('Рынок',key='-MKT-',default=True), sg.Checkbox('Ниша',key='-NICHE-',default=True), sg.Checkbox('Продукт',key='-PROD-',default=True), sg.Checkbox('Аудитория',key='-AUD-',default=True)],[sg.Checkbox('Конкуренты',key='-COMP-',default=True), sg.Checkbox('Каналы',key='-CHN-',default=True), sg.Checkbox('Цены/юнит-эка',key='-PRC-',default=True), sg.Checkbox('Креативы',key='-CRTV-',default=True)],[sg.Checkbox('SWOT/PESTEL/5 сил',key='-FRMW-',default=True), sg.Checkbox('План тестов',key='-PLAN-',default=True), sg.Checkbox('Риски',key='-RISK-',default=True)]] )],
        [sg.Button('Start', key='-START-'), sg.Button('Open Output Folder', key='-OPENOUT-'), sg.Button('View Log', key='-VIEWLOG-')],
        [sg.Multiline(key='-LOG-', size=(100,12), disabled=True)]]
    settings_col=[[sg.Checkbox('Использовать анти-капчу', key='-USEAC-', default=settings.get('use_anticaptcha',False))],
        [sg.Text('Anti-Captcha API key'), sg.Input(key='-ACKEY-', size=(40,1))],
        [sg.Text('Concurrency'), sg.Input(key='-CONC-', size=(8,1), default_text=str(settings.get('concurrency',8)))],
        [sg.Text('HTTP timeout'), sg.Input(key='-THTTP-', size=(8,1), default_text=str(settings.get('timeout_http',15)))],
        [sg.Text('Parse timeout'), sg.Input(key='-TPARSE-', size=(8,1), default_text=str(settings.get('timeout_parse',10)))],
        [sg.Text('User-Agent'), sg.Input(key='-UA-', size=(60,1), default_text=settings.get('user_agent',''))],
        [sg.Text('Proxy'), sg.Input(key='-PROXY-', size=(60,1), default_text=settings.get('proxy',''))],
        [sg.Text('Черный список доменов (через запятую)'), sg.Input(key='-BL-', size=(60,1), default_text='')],
        [sg.Text('Папка итогов'), sg.Input(key='-OUT-', size=(50,1), default_text=settings.get('output_dir','./itog')), sg.FolderBrowse('...')],
        [sg.Button('Save Settings', key='-SAVESET-')]]
    help_col=[[sg.Text('1) Заполните Research.' )],[sg.Text('2) Start.')],[sg.Text('3) Результаты в itog/.')],[sg.Text('Логи в logs/.')]]
    layout=[[sg.TabGroup([[sg.Tab('Research',research_col), sg.Tab('Settings',settings_col), sg.Tab('About / Help',help_col)]])]]
    win=sg.Window('Marketing Research Desktop (no‑LLM)', layout, finalize=True)
    last_log_path=''
    def append_log(m): win['-LOG-'].update(win['-LOG-'].get()+m+'\n')
    def run_job(values):
        nonlocal last_log_path
        segment=values['-SEG-'].strip() or 'E-com'
        topic=values['-TOPIC-'].strip() or 'topic'
        goal=values['-GOAL-'].strip(); details=values['-DETAILS-'].strip()
        geo=values['-GEO-'].strip() or 'Россия'
        pfrom=values['-PFROM-'].strip() or '2023'; pto=values['-PTO-'].strip() or '2025'
        try: min_sources=int(values['-MIN-'].strip())
        except: min_sources=30
        cur=load_settings(); conc=int(values['-CONC-'] or cur.get('concurrency',8))
        tout=int(values['-THTTP-'] or cur.get('timeout_http',15))
        ua=values['-UA-'] or cur.get('user_agent',''); proxy=values['-PROXY-'] or ''
        bl=[d.strip() for d in (values['-BL-'] or '').split(',') if d.strip()]
        out_base=values['-OUT-'] or './itog'
        run_id, out_dir=out_run_dirs(out_base, segment, topic, geo, pfrom, pto)
        logger, log_path=setup_logger(run_id); last_log_path=log_path
        append_log(f'[run] out_dir: {out_dir}')
        queries=build_queries(segment, topic, geo, pfrom, pto)
        save_csv(os.path.join(out_dir,'query_pack.csv'), [[q] for q in queries], ['query'])
        try: candidates=web_search(queries, max_results=30)
        except Exception as e:
            candidates=[]; append_log(f'Search failed: {e}')
        items, errors = collect_sources(candidates, min_sources, ua, proxy, tout, conc, bl, logger=logger)
        save_csv(os.path.join(out_dir,'source_log.csv'), [[it.get('title',''), it.get('url',''), it.get('snippet','')] for it in items], ['title','url','snippet'])
        sections=build_sections(items)
        ctx={'topic':topic,'segment':segment,'goal':goal,'details':details,'geo':geo,'period_from':pfrom,'period_to':pto,'generated_at':'','sections':sections,'stats':{'total_sources':len(candidates),'unique_sources':len(items)},'sources':[{'title':it.get('title',''),'url':it.get('url',''),'snippet':it.get('snippet','')} for it in items[:200]]}
        md=render_markdown_j2('./templates/report.md.j2', ctx)
        md_path=os.path.join(out_dir,'report.md'); txt_path=os.path.join(out_dir,'report.txt'); pdf_path=os.path.join(out_dir,'report.pdf')
        save_txt(md_path, md); save_txt(txt_path, md); save_pdf(pdf_path, md)
        save_csv(os.path.join(out_dir,'segments.csv'), [], ['segment','pains','triggers','criteria','channels'])
        save_csv(os.path.join(out_dir,'competitors.csv'), [], ['name','type','price_range','utp','weaknesses','channels'])
        save_csv(os.path.join(out_dir,'channels.csv'), [], ['channel','examples','notes'])
        append_log('[done] Готово. Откройте папку итогов — кнопка "Open Output Folder".')
    while True:
        ev, vals = win.read()
        if ev in (sg.WIN_CLOSED, 'Exit'): break
        if ev=='-SAVESET-':
            s={'use_anticaptcha': vals['-USEAC-'], 'concurrency': int(vals['-CONC-'] or 8), 'timeout_http': int(vals['-THTTP-'] or 15), 'timeout_parse': int(vals['-TPARSE-'] or 10), 'user_agent': vals['-UA-'], 'proxy': vals['-PROXY-'], 'blacklist_domains': [d.strip() for d in (vals['-BL-'] or '').split(',') if d.strip()], 'output_dir': vals['-OUT-'] or './itog'}
            save_settings(s)
            with open('.env','w',encoding='utf-8') as f: f.write(f"ANTICAPTCHA_KEY={vals['-ACKEY-'] or ''}\n")
            sg.popup('Settings saved.', keep_on_top=True)
        if ev=='-START-':
            win['-LOG-'].update('')
            threading.Thread(target=run_job, args=(vals,), daemon=True).start()
        if ev=='-OPENOUT-':
            p=vals['-OUT-'] or './itog'
            os.makedirs(p, exist_ok=True)
            try: os.startfile(p)
            except: pass
        if ev=='-VIEWLOG-':
            try: os.startfile(os.path.abspath('./logs'))
            except: pass
    win.close()

if __name__=='__main__':
    main()
