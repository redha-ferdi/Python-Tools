"""Strict asset inventory diff."""
import csv
from pathlib import Path

FIELDS=("asset_id","hostname","environment","owner","status")

def load_inventory(path):
    assets={}
    with Path(path).open(encoding="utf-8-sig",newline="") as file:
        reader=csv.DictReader(file)
        if tuple(reader.fieldnames or ())!=FIELDS:
            raise ValueError(f"{path}: expected CSV header {','.join(FIELDS)}")
        for idx,row in enumerate(reader,2):
            if None in row or any(v is None or not v.strip() for v in row.values()):
                raise ValueError(f"{path}: incomplete or extra field at line {idx}")
            clean={k:v.strip() for k,v in row.items()}
            key=clean["asset_id"]
            if key in assets: raise ValueError(f"{path}: duplicate asset_id at line {idx}")
            assets[key]=clean
    return assets

def diff(before,after):
    old,new=set(before),set(after)
    changed=[]
    for key in sorted(old&new):
        fields={f:{"before":before[key][f],"after":after[key][f]}
                for f in FIELDS[1:] if before[key][f]!=after[key][f]}
        if fields: changed.append({"asset_id":key,"changes":fields})
    return {"before_count":len(old),"after_count":len(new),
            "added":[after[k] for k in sorted(new-old)],
            "removed":[before[k] for k in sorted(old-new)],"changed":changed,
            "unchanged_count":len(old&new)-len(changed)}
