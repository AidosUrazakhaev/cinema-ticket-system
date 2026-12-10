"""Reproduce the Cinema Ticket System index benchmark in a dedicated PostgreSQL test DB.

Connection is configured with PGHOST, PGPORT, PGUSER, PGDATABASE, and optional
PGPASSWORD environment variables. The script drops/recreates only bench_1000,
bench_10000, and bench_100000; never point it at a production database.
"""
import csv
import json
import os
import statistics
import subprocess
from pathlib import Path

PSQL=os.environ.get('PSQL',r'C:\Program Files\PostgreSQL\18\bin\psql.exe')
CONN=[PSQL,'-X','-qAt','-h',os.getenv('PGHOST','127.0.0.1'),'-p',os.getenv('PGPORT','5432'),
      '-U',os.getenv('PGUSER','postgres'),'-d',os.getenv('PGDATABASE','cinema_benchmark')]
OUT=Path(__file__).resolve().parent

def sql(statement):
    p=subprocess.run(CONN+['-c',statement],text=True,capture_output=True)
    if p.returncode: raise RuntimeError(p.stderr+'\nSQL: '+statement)
    return p.stdout.strip()

def explain(query):
    raw=sql('EXPLAIN (ANALYZE, FORMAT JSON, COSTS OFF, TIMING ON, SUMMARY ON) '+query)
    data=json.loads(raw)
    return float(data[0]['Execution Time']),data[0]['Plan']

def plan_nodes(node):
    here=[{'node':node.get('Node Type'),'index':node.get('Index Name')}]
    for child in node.get('Plans',[]):here.extend(plan_nodes(child))
    return here

sql('DROP TABLE IF EXISTS bench_1000, bench_10000, bench_100000 CASCADE')
for n in (1000,10000,100000):
    sql(f"""CREATE TABLE bench_{n} AS
    SELECT i::bigint AS id, 'TKT'||lpad(i::text,9,'0') AS ticket_code,
      ((i-1)%100+1)::integer AS showtime_id, ((i-1)%1000+1)::integer AS seat_id,
      ((i-1)%5000+1)::integer AS customer_id,
      (timestamp '2026-01-01 10:00:00'+((i-1)%365)*interval '1 day') AS booked_at,
      CASE WHEN i%10=0 THEN 'cancelled' ELSE 'confirmed' END AS status
    FROM generate_series(1,{n}) AS g(i)""")

measurements=[];summary=[]
for n in (1000,10000,100000):
    table=f'bench_{n}'
    queries=[('Q1',f"SELECT id,status FROM {table} WHERE ticket_code='TKT'||lpad({n}::text,9,'0')",f'CREATE INDEX idx_{n}_ticket_code ON {table}(ticket_code)'),
             ('Q2',f"SELECT seat_id FROM {table} WHERE showtime_id=42 AND status='confirmed' ORDER BY seat_id",f'CREATE INDEX idx_{n}_show_status_seat ON {table}(showtime_id,status,seat_id)')]
    for qid,query,index_sql in queries:
        for mode in ('without_index','with_index'):
            sql(f'DROP INDEX IF EXISTS idx_{n}_ticket_code');sql(f'DROP INDEX IF EXISTS idx_{n}_show_status_seat')
            if mode=='with_index':sql(index_sql)
            sql(f'ANALYZE {table}')
            explain(query)  # one warm-up execution, excluded from timings
            samples=[];last_plan=None
            for repeat in range(1,6):
                elapsed,last_plan=explain(query);samples.append(elapsed)
                measurements.append({'rows':n,'query':qid,'index':mode,'repeat':repeat,'execution_ms':elapsed})
            summary.append({'rows':n,'query':qid,'index':mode,'mean_ms':statistics.mean(samples),
              'min_ms':min(samples),'max_ms':max(samples),'stdev_ms':statistics.stdev(samples),
              'samples':samples,'plan':plan_nodes(last_plan)})

with open(OUT/'benchmark_results.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['rows','query','index','repeat','execution_ms']);w.writeheader();w.writerows(measurements)
with open(OUT/'benchmark_summary.json','w',encoding='utf-8') as f:json.dump(summary,f,ensure_ascii=False,indent=2)
print(json.dumps(summary,ensure_ascii=False,indent=2))

