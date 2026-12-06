import os,json,urllib.request,datetime
from pathlib import Path
from html import escape
A=Path(__file__).resolve().parents[1]/'assets'
def svg(name,title,body,height=260):
 (A/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}"><rect width="900" height="{height}" rx="14" fill="#101014"/><rect x="1" y="1" width="898" height="{height-2}" rx="14" fill="none" stroke="#71303a"/><g font-family="Arial,sans-serif" fill="#eee"><text x="30" y="38" font-size="22" fill="#e9c46a">{escape(title)}</text>{body}</g></svg>')
def t(x,y,v,size=17):return f'<text x="{x}" y="{y}" font-size="{size}">{escape(str(v))}</text>'
if not os.getenv('GITHUB_TOKEN'):
 for n,title in [('stats.svg','TELEMETRIA / GITHUB'),('activity.svg','ATIVIDADE / CONTRIBUIÇÕES')]: svg(n,title,t(30,90,'Aguardando a primeira execução do GitHub Actions.'),130)
else:
 q='''query($login:String!){user(login:$login){followers{totalCount} repositories(privacy:PUBLIC,ownerAffiliations:[OWNER],first:100,orderBy:{field:UPDATED_AT,direction:DESC}){totalCount nodes{stargazerCount primaryLanguage{name}}} contributionsCollection{totalCommitContributions totalPullRequestContributions contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}}}'''
 req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':q,'variables':{'login':'Felipethanzin'}}).encode(),headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'Content-Type':'application/json','User-Agent':'stark-profile'})
 with urllib.request.urlopen(req,timeout=40) as r: data=json.load(r)
 if data.get('errors'): raise RuntimeError(data['errors'])
 u=data['data']['user']; repos=u['repositories']; c=u['contributionsCollection']; cal=c['contributionCalendar']; from collections import Counter
 langs=Counter(x['primaryLanguage']['name'] for x in repos['nodes'] if x['primaryLanguage']); body=''
 for i,(label,val) in enumerate([('Repositórios públicos',repos['totalCount']),('Seguidores',u['followers']['totalCount']),('Commits no período',c['totalCommitContributions']),('Pull requests no período',c['totalPullRequestContributions'])]): body+=t(30+(i%2)*440,85+(i//2)*40,f'{label}: {val}')
 body+=t(30,185,'Linguagens principais dos até 100 repositórios públicos recentes:',15)+t(30,218,' • '.join(f'{k}: {v}' for k,v in langs.most_common(6)) or 'Sem dados',15)
 svg('stats.svg','TELEMETRIA / GITHUB',body)
 body=t(30,75,f"Contribuições no calendário: {cal['totalContributions']}")
 for i,w in enumerate(cal['weeks']):
  for j,d in enumerate(w['contributionDays']):
   n=d['contributionCount']; color=['#25252c','#55202a','#912d3b','#c64a49','#e9c46a'][min(n,4)]; body+=f'<rect x="{30+i*15}" y="{100+j*15}" width="12" height="12" rx="2" fill="{color}"><title>{d["date"]}: {n}</title></rect>'
 body+=t(30,235,'Atualizado em '+datetime.datetime.now(datetime.timezone.utc).strftime('%d/%m/%Y UTC'),13); svg('activity.svg','ATIVIDADE / CONTRIBUIÇÕES',body)
