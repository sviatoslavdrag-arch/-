from .extract import top_terms, find_prices, extract_competitors, detect_channels, quantiles
STOP_RU="и,в,во,не,что,он,на,я,с,со,как,а,то,все,она,так,его,но,да,ты,к,у,же,вы,за,бы,по,только,ее,мне,было,вот,от,меня,еще,нет,о,из,ему,теперь,когда,даже,ну,вдруг,ли,если,уже,или,ни,быть,был,него,до,вас,нибудь,опять,уж,вам,ведь,там,потом,себя,ничего,ей,может,они,тут,где,есть,надо,ней,для,мы,тебя,их,чем,была,сам,чтоб,без,будто,чего,раз,тоже,себе,под,будет,ж,тогда,кто,этот,того,потому,этого,какой,совсем,ним,здесь,этом,один,почти,мой,тем,чтобы,нее,сейчас,были,куда,зачем,всех,никогда,можно,при,наконец,два,об,другой,хоть,после,над,больше,тот,через,эти,нас,про,всего,них,какая,много,разве,три,эту,моя,впрочем,хорошо,свою,этой,перед,иногда,лучше,чуть,том,нельзя,такой,им,более,всегда,конечно,всю,между".split(',')
STOP_EN="the,of,and,to,in,a,is,that,for,on,as,with,are,it,by,from,be,or,an,this,at,which,can,has,have,not,will,its,more,also,one,all,their,may".split(',')

def build_sections(items):
    texts=[it.get('text','') for it in items]
    tops=top_terms(texts, STOP_RU+STOP_EN, 40)
    tops_txt=", ".join([f"{w} ({c})" for w,c in tops[:20]])
    market_overview = f"Частотные термины: {tops_txt}." if tops else "Недостаточно текста."
    aud="Сегменты: B2C/B2B, 18–44. Уточнить по отзывам/карточкам."
    comps=extract_competitors(items)
    competitors_txt="\n".join([f"- {c['name']} — {c['url']}" for c in comps]) or "Добавьте источники для списка конкурентов."
    ch=detect_channels(texts)
    channels_txt="\n".join([f"- {k}: упоминаний {v}" for k,v in ch.items() if v>0]) or "Канальные сигналы не выражены."
    prices=[]
    for t in texts: prices += find_prices(t) or []
    q=quantiles(prices)
    prices_txt = f"Диапазон цен (руб): min {int(q['min'])} — Q1 {int(q['q1'])} — median {int(q['median'])} — Q3 {int(q['q3'])} — max {int(q['max'])}." if q else "Цены не найдены автоматически."
    unit = "Каркас: Цена — Переменные издержки = Маржинальный доход. Учитывать комиссии/логистику/возвраты."
    creatives = "Соберите 10–20 лучших креативов и формулировок из карточек и объявлений."
    frameworks = "SWOT/PESTEL/5 сил — заполните по шаблону."
    test_plan = "2–4 недели: посевы, контекст, A/B креативов и цен. KPI: CTR, CPC, CPA."
    risks = "Риски: блокировки источников, демпинг. Меры: диверсификация каналов, бандлы."
    return {
        'market_overview': market_overview,
        'audience': aud,
        'competitors': competitors_txt,
        'channels': channels_txt,
        'prices_and_unit': prices_txt + "\n" + unit,
        'creatives': creatives,
        'frameworks': frameworks,
        'test_plan': test_plan,
        'risks': risks
    }
