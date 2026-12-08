"""Build the standalone report from sql_scripts/10_ExportReport.sql's CSV output.

Usage: python dashboard/build_report.py [path/to/export.csv]
Uses only the Python standard library. It does not connect to Snowflake.
"""
import csv
import html
import json
from pathlib import Path
import sys

folder = Path(__file__).resolve().parent
source = Path(sys.argv[1]) if len(sys.argv) > 1 else folder / 'export.csv'
data = {}
with source.open(encoding='utf-8-sig', newline='') as handle:
    for row in csv.DictReader(handle):
        data.setdefault(row['SECTION'], []).append(json.loads(row['DATA']))

overview = data['overview'][0]
if len(data.get('quality', [])) != 19 or any(r['STATUS'] != 'PASS' for r in data['quality']):
    raise SystemExit('Refusing to publish a report without all 19 passing quality checks.')
if overview['MATCHES'] != len(data['matches']):
    raise SystemExit('Exported match count disagrees with its match list.')

# These are saved query results, not fabricated chart values.
data['batting'].sort(key=lambda r: (-r['RUNS'], r['PLAYER_NAME']))
data['bowling'] = sorted((r for r in data['bowling'] if r['LEGAL_BALLS'] >= 60),
                        key=lambda r: (r['ECONOMY'], -r['WICKETS'], r['PLAYER_NAME']))
data['teams'].sort(key=lambda r: (-(r.get('WIN_PERCENTAGE') or 0), -r['WINS'], r['TEAM_NAME']))
data['venues'].sort(key=lambda r: -r['AVERAGE_INNINGS_RUNS'])
data['trends'].sort(key=lambda r: (r['YEAR'], r['MONTH'], -r['RUNS'], r['PLAYER_NAME']))

escape = html.escape
def number(value):
    return f'{value:,}' if isinstance(value, int) else str(value)

def table(rows, columns, searchable=False):
    head = ''.join(f'<th scope="col">{escape(title)}</th>' for key, title in columns)
    body = ''.join('<tr>'+''.join(f'<td>{escape(number(r.get(key,"—")))}</td>'
                                for key, title in columns)+'</tr>' for r in rows)
    search = '<label class="search">Find a player <input type="search" placeholder="Type a name" oninput="filterRows(this)"></label>' if searchable else ''
    return search+f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div><p class="empty" hidden>No players match that name.</p>'

def bars(rows, label, value, suffix=''):
    maximum = max((r[value] or 0 for r in rows), default=1) or 1
    return ''.join(f'<div class="bar-row"><span>{escape(r[label])}</span><div class="track"><div style="width:{100*(r[value] or 0)/maximum:.2f}%"></div></div><strong>{escape(number(r[value]))}{suffix}</strong></div>' for r in rows)

cards = [('Matches',overview['MATCHES']),('Delivery events',overview['DELIVERIES']),
         ('Delivery runs',overview['RUNS']),('Players',overview['PLAYERS'])]
cards_html = ''.join(f'<div class="stat"><span>{label}</span><strong>{number(value)}</strong></div>' for label,value in cards)
quality_table = table(sorted(data['quality'],key=lambda r:r['CHECK_NAME']), [('CHECK_NAME','Check'),('VIOLATIONS','Problems'),('STATUS','Result')])

page = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cricket analytics | Snowflake project</title>
<style>
:root{--ink:#183d35;--paper:#f5f4ef;--line:#daddd3;--muted:#60736b;--green:#20755f}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
header{background:var(--ink);color:#fff;padding:48px max(24px,calc((100vw - 1180px)/2)) 42px}header .eyebrow{font-size:12px;letter-spacing:2px;text-transform:uppercase;color:#b1d5c3}h1{font-size:clamp(32px,5vw,52px);line-height:1.13;letter-spacing:-1.5px;margin:14px 0}header p{max-width:740px;color:#d4e2dc;margin:12px 0}header a{color:#fff}main{max-width:1228px;margin:auto;padding:28px 24px 50px}.scope{padding:13px 18px;border:1px solid var(--line);background:#fff;border-radius:9px;color:var(--muted)}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:24px 0}.stat{background:#fff;border:1px solid var(--line);border-radius:10px;padding:20px 24px}.stat span{display:block;color:var(--muted);font-size:13px}.stat strong{display:block;font-size:34px;line-height:1.4;font-weight:650;font-variant-numeric:tabular-nums}nav{display:flex;gap:8px;flex-wrap:wrap;margin:24px 0}nav button{border:1px solid var(--line);border-radius:6px;padding:10px 18px;background:#fff;color:var(--ink);font:inherit;cursor:pointer}nav button[aria-selected=true]{background:var(--ink);color:#fff;border-color:var(--ink)}button:focus-visible,input:focus-visible{outline:3px solid #b78b38;outline-offset:3px}[hidden]{display:none!important}.grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px}.panel{min-width:0;background:#fff;border:1px solid var(--line);border-radius:10px;padding:24px;margin-bottom:20px}h2{font-size:21px;letter-spacing:-.35px;margin:0 0 4px}h3{font-size:17px;margin:0 0 12px}.note{color:var(--muted);font-size:13px;margin:0 0 20px}.bar-row{display:grid;grid-template-columns:125px 1fr 46px;gap:12px;align-items:center;margin:13px 0;font-size:13px}.bar-row strong{text-align:right}.track{height:17px;background:#edf0e9;border-radius:3px}.track div{height:100%;background:var(--green);border-radius:3px}.search{display:flex;align-items:center;gap:12px;margin:18px 0;color:var(--muted);font-size:13px}input{padding:10px 13px;border:1px solid #bcc9c0;border-radius:6px;font:inherit;min-width:220px}.table-wrap{overflow:auto;max-height:560px}table{border-collapse:collapse;width:100%;font-size:13px;text-align:left}th{font-size:11px;text-transform:uppercase;letter-spacing:.7px;background:#f1f4ee;position:sticky;top:0;color:#4a6359}th,td{padding:11px 13px;border-bottom:1px solid #e8ece5;white-space:nowrap}td:not(:first-child){font-variant-numeric:tabular-nums}tbody tr:hover{background:#f7f9f4}.badge{display:inline-block;background:#e5f1e8;color:#286345;padding:5px 12px;border-radius:30px;font-size:12px;font-weight:650}.steps{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:20px 0}.steps span{background:#eff3ec;padding:8px 14px;border-radius:5px;font-size:12px}footer{color:var(--muted);font-size:12px;border-top:1px solid var(--line);padding-top:22px;margin-top:24px}footer a{color:var(--ink)}code{background:#edf1e9;padding:3px 6px;border-radius:4px}.empty{color:var(--muted)}
@media(max-width:760px){.stats{grid-template-columns:1fr 1fr}.grid{grid-template-columns:1fr}.panel{padding:18px}.bar-row{grid-template-columns:105px 1fr 42px;gap:8px}header{padding:32px 24px}main{padding:20px 16px}.search{align-items:flex-start;flex-direction:column}input{width:100%}}
</style></head><body>
<header><div class="eyebrow">Snowflake · SQL · Cricket data</div><h1>From match files<br>to cricket insights.</h1><p>A small data warehouse built from Cricsheet JSON. This report brings together the batting, bowling and team results from the verified Snowflake run.</p></header>
<main><div class="scope">__SCOPE__</div><div class="stats">__CARDS__</div>
<nav role="tablist" aria-label="Report sections"><button id="tab-overview" role="tab" aria-controls="overview" aria-selected="true" onclick="showPanel('overview',this)">Overview</button><button id="tab-batting" role="tab" aria-controls="batting" aria-selected="false" onclick="showPanel('batting',this)">Batting</button><button id="tab-bowling" role="tab" aria-controls="bowling" aria-selected="false" onclick="showPanel('bowling',this)">Bowling</button><button id="tab-trends" role="tab" aria-controls="trends" aria-selected="false" onclick="showPanel('trends',this)">Monthly runs</button><button id="tab-pipeline" role="tab" aria-controls="pipeline" aria-selected="false" onclick="showPanel('pipeline',this)">Pipeline checks</button></nav>
<section id="overview" role="tabpanel" aria-labelledby="tab-overview"><div class="grid"><article class="panel"><h2>Leading run scorers</h2><p class="note">Batter runs in the loaded matches; super overs excluded.</p>__BATTING_BARS__</article><article class="panel"><h2>Team wins</h2><p class="note">Counts for this sample. Each team has a different number of recorded matches.</p>__TEAM_BARS__</article></div><article class="panel"><h2>Team results</h2><p class="note">Win percentage uses only matches with a recorded winner.</p>__TEAM_TABLE__</article><div class="grid"><article class="panel"><h2>Venue scoring</h2><p class="note">Average recorded innings runs, including shortened innings.</p>__VENUE_TABLE__</article><article class="panel"><h2>Toss and match result</h2><p class="note">Association within the sample, not evidence that a toss decision causes a win.</p>__TOSS_TABLE__</article></div></section>
<section id="batting" role="tabpanel" aria-labelledby="tab-batting" hidden><article class="panel"><h2>Batting performance</h2><p class="note">Runs credited to the batter. Extras are excluded.</p>__BATTERS__</article></section>
<section id="bowling" role="tabpanel" aria-labelledby="tab-bowling" hidden><article class="panel"><h2>Bowling performance</h2><p class="note">At least 60 legal balls. Economy excludes byes, leg-byes and penalty extras; run-outs do not count as bowler wickets.</p>__BOWLERS__</article></section>
<section id="trends" role="tabpanel" aria-labelledby="tab-trends" hidden><article class="panel"><h2>Monthly batting runs</h2><p class="note">The current sample covers only part of October 2023. A longer dataset is needed to assess performance over time.</p>__TRENDS__</article></section>
<section id="pipeline" role="tabpanel" aria-labelledby="tab-pipeline" hidden><article class="panel"><span class="badge">19 / 19 quality checks passed</span><h2 style="margin-top:16px">A traceable path through Snowflake</h2><div class="steps"><span>Stage files</span>→<span>RAW revisions</span>→<span>CLEAN tables</span>→<span>Dimensions &amp; facts</span>→<span>Reporting views</span></div><p class="note">One pipeline procedure and an optional task. Scheduling is suspended. This report is a saved export and does not query Snowflake when opened.</p>__RUNS__</article><article class="panel"><h2>Validation results</h2><p class="note">Checks reconcile raw JSON to clean data, validate row keys and measurements, and check fact-table dimension references.</p>__QUALITY__</article></section>
<footer>Data: <a href="https://cricsheet.org/">Cricsheet</a>, under the <a href="https://opendatacommons.org/licenses/by/1-0/">Open Data Commons Attribution License 1.0</a>. This is a partial tournament sample. Analysis and transformation by <a href="https://github.com/avneetxsingh/snowflake-cricket-analytics">Snowflake Cricket Analytics</a>.<br>Delivery-run totals exclude innings-level penalty adjustments outside recorded deliveries. See documentation/METRICS.md for definitions. Snapshot exported __EXPORT_DATE__.</footer></main>
<script>
function showPanel(id,button){document.querySelectorAll('[role=tabpanel]').forEach(p=>p.hidden=p.id!==id);document.querySelectorAll('[role=tab]').forEach(b=>b.setAttribute('aria-selected',String(b===button)));}
function filterRows(input){const panel=input.closest('article'),q=input.value.toLowerCase().trim();let found=0;panel.querySelectorAll('tbody tr').forEach(row=>{const match=row.cells[0].textContent.toLowerCase().includes(q);row.hidden=!match;if(match)found++;});panel.querySelector('.empty').hidden=found!==0;}
document.querySelector('[role=tablist]').addEventListener('keydown',event=>{const keys=['ArrowLeft','ArrowRight','Home','End'];if(!keys.includes(event.key))return;const buttons=[...event.currentTarget.querySelectorAll('button')];let i=buttons.indexOf(document.activeElement);if(i<0)return;i=event.key==='Home'?0:event.key==='End'?buttons.length-1:(i+(event.key==='ArrowRight'?1:-1)+buttons.length)%buttons.length;event.preventDefault();buttons[i].focus();buttons[i].click();});
</script></body></html>'''

replacements = {
    '__SCOPE__':f"{overview['FIRST_DATE']} to {overview['LAST_DATE']} · {overview['MATCHES']} verified matches · Partial 2023 World Cup sample",
    '__CARDS__':cards_html,
    '__BATTING_BARS__':bars(data['batting'][:8],'PLAYER_NAME','RUNS'),
    '__TEAM_BARS__':bars(data['teams'],'TEAM_NAME','WINS'),
    '__TEAM_TABLE__':table(data['teams'],[('TEAM_NAME','Team'),('MATCHES_PLAYED','Played'),('WINS','Wins'),('DECIDED_MATCHES','Decided'),('WIN_PERCENTAGE','Win %')]),
    '__VENUE_TABLE__':table(data['venues'],[('CITY','City'),('INNINGS_RECORDED','Innings'),('AVERAGE_INNINGS_RUNS','Avg runs')]),
    '__TOSS_TABLE__':table(data['toss'],[('TOSS_DECISION','Decision'),('DECIDED_MATCHES','Matches'),('TOSS_WINNER_MATCH_WINS','Wins'),('WIN_PERCENTAGE','Win %')]),
    '__BATTERS__':table(data['batting'],[('PLAYER_NAME','Player'),('MATCHES_BATTED','Matches batted'),('RUNS','Runs'),('FOURS','Fours'),('SIXES','Sixes')],True),
    '__BOWLERS__':table(data['bowling'],[('PLAYER_NAME','Player'),('MATCHES_BOWLED','Matches bowled'),('LEGAL_BALLS','Legal balls'),('RUNS_CONCEDED','Runs'),('WICKETS','Wickets'),('ECONOMY','Economy')],True),
    '__TRENDS__':table(data['trends'],[('PLAYER_NAME','Player'),('YEAR','Year'),('MONTH','Month'),('MATCHES_BATTED','Matches batted'),('RUNS','Runs')],True),
    '__RUNS__':table(data['runs'],[('STATUS','Status'),('MATCH_COUNT','Matches'),('DELIVERY_COUNT','Deliveries')]),
    '__QUALITY__':quality_table,
    '__EXPORT_DATE__':overview['EXPORTED_AT'].split()[0],
}
for marker,value in replacements.items():
    page=page.replace(marker,value)
destination=folder/'cricket_dashboard.html'
destination.write_text(page,encoding='utf-8')
print(f'Created {destination.name}: {overview["MATCHES"]} matches, {overview["DELIVERIES"]:,} deliveries.')
