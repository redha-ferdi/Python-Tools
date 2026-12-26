from datetime import datetime,timezone
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
import threading
import unittest
from ittools import inventory,sla,disk,health
from ittools.__main__ import main

ROOT=Path(__file__).resolve().parents[1]
class Tests(unittest.TestCase):
    def test_inventory(self):
        r=inventory.diff(inventory.load_inventory(ROOT/"examples/inventory-before.csv"),inventory.load_inventory(ROOT/"examples/inventory-after.csv"))
        self.assertEqual([x["asset_id"] for x in r["added"]],["A005"])
        self.assertEqual([x["asset_id"] for x in r["removed"]],["A004"])
        self.assertEqual(len(r["changed"]),2)
        self.assertEqual(r["unchanged_count"],1)
    def test_inventory_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.csv";p.write_text("asset_id,hostname,environment,owner,status\nx,a,b,c,d\nx,e,f,g,h\n")
            with self.assertRaises(ValueError):inventory.load_inventory(p)
    def test_inventory_shape(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.csv";p.write_text("asset_id,hostname,environment,owner,status\nx,a,b,c\n")
            with self.assertRaises(ValueError):inventory.load_inventory(p)
    def test_sla(self):
        r=sla.metrics(sla.load_incidents(ROOT/"examples/incidents.csv"),sla.parse_time("2026-01-15T12:00:00Z"))
        self.assertEqual((r["total"],r["open"],r["resolved"],r["breached_open"]),(5,2,3,1))
        self.assertEqual(r["mttr_hours"],15.67)
        self.assertEqual(r["by_priority"]["P2"]["resolved_within_sla_pct"],0)
    def test_future_resolution(self):
        row=("i","P1",sla.parse_time("2026-01-15T00:00:00Z"),sla.parse_time("2026-01-16T00:00:00Z"))
        self.assertEqual(sla.metrics([row],sla.parse_time("2026-01-15T12:00:00Z"))["open"],1)
    def test_empty_sla(self): self.assertIsNone(sla.metrics([],datetime.now(timezone.utc))["mttr_hours"])
    def test_timezone(self):
        with self.assertRaises(ValueError): sla.parse_time("2026-01-15T12:00:00")
    def test_disk(self):
        self.assertEqual(disk.assess(100,30)["status"],"OK")
        self.assertEqual(disk.assess(100,20)["status"],"WARNING")
        self.assertEqual(disk.assess(100,10)["status"],"CRITICAL")
    def test_disk_invalid(self):
        with self.assertRaises(ValueError):disk.assess(0,0)
        with self.assertRaises(ValueError):disk.assess(100,20,10,20)
    def test_disk_local(self):self.assertGreater(disk.local_disk(ROOT)["total_bytes"],0)
    def test_url_validation(self):
        for v in ["http://example.invalid","ftp://localhost/file","https://u:p@example.invalid/","https://example.invalid/?token=x","https://example.invalid:99999"]:
            with self.subTest(v=v):
                with self.assertRaises(ValueError):health.validate_url(v)
        self.assertEqual(health.validate_url("http://127.0.0.1:1234/"),"http://127.0.0.1:1234/")
    def test_http_and_redirect(self):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path=="/redirect":
                    self.send_response(302);self.send_header("Location","/ok")
                else:self.send_response(200)
                self.end_headers()
        server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            base=f"http://127.0.0.1:{server.server_port}"
            self.assertTrue(health.check("local",base+"/ok")["ok"])
            r=health.check("redirect",base+"/redirect")
            self.assertEqual(r["http_status"],302)
            self.assertFalse(r["ok"])
        finally:server.shutdown();server.server_close();thread.join()
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"result.json";args=["inventory",str(ROOT/"examples/inventory-before.csv"),str(ROOT/"examples/inventory-after.csv"),"--output",str(p)]
            self.assertEqual(main(args),0);content=p.read_bytes()
            self.assertEqual(json.loads(content)["after_count"],4)
            with self.assertRaises(SystemExit) as exc:main(args)
            self.assertEqual(exc.exception.code,2);self.assertEqual(content,p.read_bytes())

if __name__=="__main__":unittest.main()
