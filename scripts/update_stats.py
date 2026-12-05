"""Render a local SVG from GitHub's visible contribution calendar."""
import os, json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
DAY = timedelta(days=1)

def gql(query, variables):
    req = Request('https://api.github.com/graphql', data=json.dumps({'query':query,'variables':variables}).encode(), headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json','User-Agent':'profile-contribution-stats'})
    with urlopen(req, timeout=30) as response:
        result = json.load(response)
    if result.get('errors') or not result.get('data'):
        raise RuntimeError('GitHub GraphQL request failed: '+str(result.get('errors', 'missing data')))
    return result['data']

def collect(login, today):
    user = gql('query($login:String!){user(login:$login){createdAt}}', {'login':login})['user']
    start = date.fromisoformat(user['createdAt'][:10])
    counts = {}
    cursor = start
    while cursor <= today:
        end = min(cursor + timedelta(days=364), today)
        q = '''query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'''
        data = gql(q, {'login':login,'from':cursor.isoformat()+'T00:00:00Z','to':end.isoformat()+'T23:59:59Z'})
        for week in data['user']['contributionsCollection']['contributionCalendar']['weeks']:
            for day in week['contributionDays']:
                d = date.fromisoformat(day['date'])
                if cursor <= d <= end:
                    counts[d] = day['contributionCount']
        cursor = end + DAY
    if not counts:
        raise RuntimeError('Empty contribution calendar; preserving previous SVG')
    return start, counts

def calculate(counts, today):
    active = sorted(d for d,n in counts.items() if n > 0 and d <= today)
    longest = run = 0
    best_start = best_end = run_start = prev = None
    for d in active:
        if prev is None or d != prev + DAY:
            run, run_start = 1, d
        else:
            run += 1
        if run > longest:
            longest, best_start, best_end = run, run_start, d
        prev = d
    end = today if counts.get(today,0) else today - DAY
    current = 0
    cursor = end
    while counts.get(cursor,0)>0:
        current += 1
        cursor -= DAY
    return sum(n for d,n in counts.items() if d<=today), current, longest, (cursor+DAY,end) if current else None, (best_start,best_end) if longest else None

def fmt(d):
    return d.strftime('%b %d, %Y')

def span(pair):
    if not pair: return 'No active streak'
    a,b=pair
    return fmt(a) if a==b else f'{fmt(a)} – {fmt(b)}'

def render(stats=None,start=None,today=None):
    vals=['—']*3 if stats is None else [f'{stats[0]:,}',str(stats[1]),str(stats[2])]
    subs=['Awaiting first sync','Awaiting first sync','Awaiting first sync'] if stats is None else [f'Since {fmt(start)}',span(stats[3]),span(stats[4])]
    note='Awaiting first GitHub Actions run' if stats is None else f'VISIBLE CONTRIBUTIONS / UPDATED {today.isoformat()} UTC'
    s=['''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="294" viewBox="0 0 1000 294" role="img"><title>GitHub contribution statistics</title><desc>Visible total contributions, current and longest streak in days.</desc><defs><pattern id="grid" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M26 0H0V26" fill="none" stroke="#69efb5" stroke-opacity=".045"/></pattern></defs><rect x="1" y="1" width="998" height="292" rx="14" fill="#101820" stroke="#243b3d" stroke-width="2"/><rect x="3" y="3" width="994" height="288" rx="12" fill="url(#grid)"/><rect x="28" y="24" width="5" height="34" rx="2.5" fill="#69efb5"/><g font-family="DejaVu Sans, Arial, sans-serif"><text x="48" y="50" font-size="23" font-weight="700" fill="#69efb5">05</text><text x="102" y="51" font-size="29" font-weight="700" fill="#69efb5">GitHub Stats</text><text x="970" y="48" font-size="13" text-anchor="end" font-family="monospace" fill="#769c92">CONTRIBUTION TELEMETRY</text><path d="M28 73H972 M333 94V239 M667 94V239" fill="none" stroke="#243b3d" stroke-width="2"/><g fill="none" stroke="#69efb5"><circle cx="500" cy="147" r="53" stroke-opacity=".13" stroke-width="7"/><circle cx="500" cy="147" r="53" stroke-width="3" stroke-dasharray="82 12 70 12 126 31" transform="rotate(-90 500 147)"/><path d="M37 99h17l8-8h22M963 99h-17l-8-8h-22M37 235h17l8 8h22M963 235h-17l-8 8h-22" stroke-opacity=".3" stroke-width="1.5"/></g>''']
    for i,(x,label) in enumerate(zip((166,500,834),('Total Contributions','Current Streak','Longest Streak'))):
        s.append(f'<text x="{x}" y="160" font-size="44" text-anchor="middle" font-weight="700" fill="#69efb5">{escape(vals[i])}</text><text x="{x}" y="216" font-size="20" text-anchor="middle" font-weight="700" fill="#dce8e7">{label}</text><text x="{x}" y="239" font-size="12" text-anchor="middle" fill="#a6b8bf">{escape(subs[i])}</text>')
    s.append(f'<path d="M28 255H972" stroke="#243b3d"/><text x="40" y="277" font-size="11" fill="#769c92" font-family="monospace">{escape(note)}</text><text x="960" y="277" text-anchor="end" font-size="11" fill="#769c92" font-family="monospace">DAYS / UTC</text></g></svg>\n')
    return ''.join(s)

if __name__=='__main__':
    today = datetime.now(timezone.utc).date()
    start, counts = collect(os.environ.get('GITHUB_REPOSITORY_OWNER','dmitriirychkov'), today)
    target=ROOT/'panels'/'stats.svg'
    target.write_text(render(calculate(counts,today),start,today),encoding='utf-8')
