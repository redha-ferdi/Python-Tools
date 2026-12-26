"""Resolution SLA metrics with explicit UTC reference time."""
import csv
from datetime import datetime,timezone
from pathlib import Path

TARGETS={"P1":4,"P2":8,"P3":24,"P4":72}
FIELDS=("incident_id","priority","opened_at","resolved_at")

def parse_time(value):
    t=datetime.fromisoformat(value.replace("Z","+00:00"))
    if t.tzinfo is None or t.utcoffset() is None: raise ValueError("Timestamp must include timezone")
    return t.astimezone(timezone.utc)

def load_incidents(path):
    rows=[];seen=set()
    with Path(path).open(encoding="utf-8-sig",newline="") as file:
        reader=csv.DictReader(file)
        if tuple(reader.fieldnames or ())!=FIELDS: raise ValueError("Invalid incident CSV header")
        for idx,r in enumerate(reader,2):
            if None in r or any(v is None for v in r.values()): raise ValueError(f"Malformed row {idx}")
            r={k:v.strip() for k,v in r.items()}
            if not r["incident_id"] or r["incident_id"] in seen or r["priority"] not in TARGETS:
                raise ValueError(f"Invalid incident ID or priority at row {idx}")
            start=parse_time(r["opened_at"]);end=parse_time(r["resolved_at"]) if r["resolved_at"] else None
            if end and end<start: raise ValueError(f"Resolution before opening at row {idx}")
            seen.add(r["incident_id"])
            rows.append((r["incident_id"],r["priority"],start,end))
    return rows

def metrics(rows,as_of):
    if as_of.tzinfo is None or as_of.utcoffset() is None: raise ValueError("as_of must be timezone aware")
    buckets={p:{"total":0,"open":0,"resolved":0,"breached_open":0,"breached_resolved":0,"resolved_hours":[]} for p in TARGETS}
    durations=[]
    for incident,priority,start,end in rows:
        if start>as_of: continue
        if end and end>as_of: end=None
        b=buckets[priority];b["total"]+=1
        hours=((end or as_of)-start).total_seconds()/3600
        breached=hours>TARGETS[priority]
        if end:
            b["resolved"]+=1;b["breached_resolved"]+=int(breached)
            b["resolved_hours"].append(hours);durations.append(hours)
        else:
            b["open"]+=1;b["breached_open"]+=int(breached)
    for p,b in buckets.items():
        values=b.pop("resolved_hours")
        b["mttr_hours"]=round(sum(values)/len(values),2) if values else None
        b["target_hours"]=TARGETS[p]
        b["resolved_within_sla_pct"]=round(100*(b["resolved"]-b["breached_resolved"])/b["resolved"],2) if b["resolved"] else None
    return {"as_of":as_of.astimezone(timezone.utc).isoformat(),"by_priority":buckets,
            "total":sum(b["total"] for b in buckets.values()),
            "open":sum(b["open"] for b in buckets.values()),
            "resolved":len(durations),"mttr_hours":round(sum(durations)/len(durations),2) if durations else None,
            "breached_open":sum(b["breached_open"] for b in buckets.values())}
