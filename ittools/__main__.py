import argparse
import json
from pathlib import Path
from . import inventory,sla,health,disk

def main(argv=None):
    parser=argparse.ArgumentParser(description="IT operations toolkit")
    commands=parser.add_subparsers(dest="command",required=True)
    p=commands.add_parser("inventory");p.add_argument("before",type=Path);p.add_argument("after",type=Path)
    p=commands.add_parser("sla");p.add_argument("input",type=Path);p.add_argument("--as-of",required=True)
    p=commands.add_parser("health");p.add_argument("input",type=Path);p.add_argument("--timeout",type=float,default=3)
    p=commands.add_parser("disk");p.add_argument("path",type=Path);p.add_argument("--warning",type=float,default=20);p.add_argument("--critical",type=float,default=10)
    for sub in commands.choices.values(): sub.add_argument("--output",type=Path)
    a=parser.parse_args(argv)
    try:
        if a.output and a.output.exists(): raise ValueError("Output already exists")
        if a.command=="inventory": result=inventory.diff(inventory.load_inventory(a.before),inventory.load_inventory(a.after))
        elif a.command=="sla": result=sla.metrics(sla.load_incidents(a.input),sla.parse_time(a.as_of))
        elif a.command=="health": result=[health.check(name,url,a.timeout) for name,url in health.load_endpoints(a.input)]
        else: result=disk.local_disk(a.path,a.warning,a.critical)
        text=json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+"\n"
        if a.output:
            with a.output.open("x",encoding="utf-8") as file:file.write(text)
        else: print(text,end="")
    except (OSError,ValueError) as exc: parser.exit(2,f"Error: {exc}\n")
    if a.command=="health" and any(not item["ok"] for item in result): return 1
    if a.command=="disk" and result["status"]=="CRITICAL": return 1
    return 0

if __name__=="__main__": raise SystemExit(main())
