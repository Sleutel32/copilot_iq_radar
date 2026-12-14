#!/usr/bin/env python3
"""Public feed collector; Python standard library only."""
from enrich import enrich
import datetime as dt, email.utils, html, json, pathlib, re, urllib.request, xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parent
UA={'User-Agent':'Mozilla/5.0 (compatible; FrontierRadar/1.0)','Accept':'application/json, application/rss+xml, application/xml, */*'}
KEYWORDS=('copilot','work iq','fabric iq','foundry iq','frontier','agent','cowork','scout','ontology','microsoft iq','foundry','mcp','power bi')
FEEDS=[('Microsoft Copilot Blog','https://techcommunity.microsoft.com/t5/s/gxcuf89792/rss/board?board.id=microsoft-copilot-blog'),('Microsoft 365 Copilot Blog','https://techcommunity.microsoft.com/t5/s/gxcuf89792/rss/board?board.id=Microsoft365CopilotBlog')]
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=35) as r:return r.read()
def plain(s):return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',str(s or '')))).strip()[:700]
def topics(s):
    t=s.lower();found=[]
    for name,term in [('Work IQ','work iq'),('Fabric IQ','fabric iq'),('Foundry IQ','foundry iq'),('Frontier','frontier'),('Agents','agent'),('Copilot','copilot')]:
        if term in t:found.append(name)
    return found or ['Copilot']
def iso(s):
    if not s:return dt.datetime.now(dt.timezone.utc).isoformat()
    try:return email.utils.parsedate_to_datetime(s).astimezone(dt.timezone.utc).isoformat()
    except Exception:
        try:return dt.datetime.fromisoformat(s.replace('Z','+00:00')).isoformat()
        except Exception:return dt.datetime.now(dt.timezone.utc).isoformat()
def add(d,item):
    if not item.get('title') or not item.get('url'):return
    d[item['id']]=item
def rss(d,source,url):
    root=ET.fromstring(get(url))
    for el in root.findall('.//item')[:100]:
        text=lambda key:el.findtext(key) or ''
        title=plain(text('title'));desc=plain(text('description'));link=text('link').strip();guid=text('guid').strip() or link
        if not any(k in (title+' '+desc).lower() for k in KEYWORDS):continue
        add(d,dict(id=source+':'+guid,title=title,description=desc,date=iso(text('pubDate')),url=link,source=source,topics=topics(title+' '+desc),release=''))
def roadmap(d):
    # Public Microsoft 365 release communications JSON endpoint; paginate modestly.
    base='https://www.microsoft.com/releasecommunications/api/v2/m365'
    for skip in (0,200,400):
        url=base+'?$top=200&$skip='+str(skip)+'&$orderby=created%20desc'
        raw=json.loads(get(url))
        rows=raw.get('value',[]) if isinstance(raw,dict) else raw
        if not isinstance(rows,list):raise ValueError('Unexpected roadmap response')
        for x in rows:
            title=plain(x.get('title',''));desc=plain(x.get('description',''));products=' '.join(x.get('products') or []);combined=title+' '+desc+' '+products
            if not any(k in combined.lower() for k in KEYWORDS):continue
            id_=str(x.get('id') or '')
            if not id_:continue
            add(d,dict(id='m365:'+id_,title=title,description=desc,date=iso(x.get('modified') or x.get('lastModified') or x.get('created')),url='https://www.microsoft.com/microsoft-365/roadmap?id='+id_,source='Microsoft Copilot Roadmap',topics=topics(combined),release=str(x.get('generalAvailabilityDate') or ''),status=str(x.get('status') or '')))
        if len(rows)<200:break
def fabric(d):
    # Independent community mirror of official Fabric roadmap; clearly labelled.
    for page in range(1,4):
        url='https://www.fabric-gps.com/api/releases?page_size=100&page='+str(page)+'&sort=last_modified'
        raw=json.loads(get(url));rows=raw.get('data',[]) if isinstance(raw,dict) else []
        if not isinstance(rows,list):break
        for x in rows:
            product=str(x.get('product_name') or x.get('product') or '');title=plain(x.get('title') or x.get('name') or x.get('release_name') or '');desc=plain(x.get('description') or x.get('overview') or '')
            if product.lower()!='iq' and not any(k in (title+' '+desc).lower() for k in KEYWORDS):continue
            ident=str(x.get('release_item_id') or x.get('id') or title)
            add(d,dict(id='fabric:'+ident,title=title,description=desc,date=iso(x.get('last_modified') or x.get('modified_at') or x.get('updated_at')),url='https://roadmap.fabric.microsoft.com/?product=iq',source='Fabric GPS (community)',topics=topics(title+' '+desc+' '+product),release=str(x.get('release_date') or '')))
        if len(rows)<100:break
    
def main():
    dest=ROOT/'data.json'
    try:previous=json.loads(dest.read_text(encoding='utf8')).get('items',[])
    except Exception:previous=[]
    data={x['id']:x for x in previous if isinstance(x,dict) and x.get('id')}
    successes=[];failures=[]
    for name,url in FEEDS:
        try:rss(data,name,url);successes.append(name)
        except Exception as e:failures.append(name+': '+str(e))
    for name,fn in [('Microsoft roadmap',roadmap),('Fabric GPS',fabric)]:
        try:fn(data);successes.append(name)
        except Exception as e:failures.append(name+': '+str(e))
    if not successes:raise RuntimeError('All feeds failed; previous data preserved. '+ '; '.join(failures))
    cutoff=dt.datetime.now(dt.timezone.utc)-dt.timedelta(days=365)
    result=[]
    for x in data.values():
        try:valid=dt.datetime.fromisoformat(x['date'].replace('Z','+00:00'))>=cutoff
        except Exception:valid=True
        if valid:result.append(x)
    result.sort(key=lambda x:x.get('date',''),reverse=True)
    enrich(result[:1500])
    dest.write_text(json.dumps({'updated':dt.datetime.now(dt.timezone.utc).isoformat(),'items':result[:1500],'sources_ok':successes,'sources_failed':failures},ensure_ascii=False,indent=2),encoding='utf8')
    print('Updated',len(result),'items; OK:',successes,'Errors:',failures)
if __name__=='__main__':main()
