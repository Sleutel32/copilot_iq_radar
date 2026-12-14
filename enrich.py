"""Conservative status detection, priority, and optional Azure Translator translations."""
import json,os,re,urllib.request

def stage(item):
    raw=str(item.get('status') or '').lower()
    if any(k in raw for k in ('launched','generally available','general availability','released','rolling out','available')):return 'Beschikbaar'
    if any(k in raw for k in ('preview','pilot','beta')):return 'Preview'
    if any(k in raw for k in ('development','planned','announced','coming soon')):return 'Aangekondigd'
    # Blog prose is not reliable evidence for a feature's release stage.
    return 'Onbekend'

def enrich(items):
    key=os.getenv('AZURE_TRANSLATOR_KEY','').strip();region=os.getenv('AZURE_TRANSLATOR_REGION','').strip();endpoint=(os.getenv('AZURE_TRANSLATOR_ENDPOINT') or 'https://api.cognitive.microsofttranslator.com').rstrip('/')
    translated=0
    for item in items:
        item['stage']=stage(item)
        combined=(item.get('title','')+' '+item.get('description','')).lower()
        item['important']=bool(re.search(r'\b(general availability|generally available|now available|public preview|new agent|new capability|launch|released|introducing|announcing|frontier|work iq|fabric iq|foundry iq)\b',combined))
        if not key or item.get('summary_nl') or not item.get('description'):continue
        if translated>=80:continue
        text=item['description'][:450]
        req=urllib.request.Request(endpoint+'/translate?api-version=3.0&to=nl',data=json.dumps([{'Text':text}]).encode(),headers={'Ocp-Apim-Subscription-Key':key,'Ocp-Apim-Subscription-Region':region,'Content-Type':'application/json'},method='POST')
        try:
            with urllib.request.urlopen(req,timeout=12) as response:output=json.load(response)
            nl=output[0]['translations'][0]['text'].strip()
            if nl:item['summary_nl']=nl;translated+=1
        except Exception as e:print('Translation skipped:',str(e)[:100]);break
    print('Dutch translations created:',translated)
