"""Check explicitly configured URLs, without discovery or redirects."""
import ipaddress
import json
from pathlib import Path
import ssl
import time
from urllib.error import HTTPError,URLError
from urllib.parse import urlsplit
from urllib.request import build_opener,HTTPRedirectHandler,HTTPSHandler,ProxyHandler,Request

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl): return None

def validate_url(url):
    if not isinstance(url,str) or len(url)>1024 or any(c.isspace() or ord(c)<32 for c in url):
        raise ValueError("Invalid URL")
    try:
        p=urlsplit(url)
        port=p.port
    except ValueError as exc: raise ValueError("Invalid URL") from exc
    if not p.hostname or p.username is not None or p.password is not None or p.query or p.fragment:
        raise ValueError("URL must not contain credentials, query or fragment")
    if port is not None and not 1<=port<=65535: raise ValueError("Invalid port")
    if p.scheme=="https": return url
    if p.scheme=="http":
        if p.hostname=="localhost": return url
        try:
            if ipaddress.ip_address(p.hostname).is_loopback: return url
        except ValueError: pass
    raise ValueError("Only HTTPS or explicit local HTTP is permitted")

def load_endpoints(path):
    data=json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data,list) or not 1<=len(data)<=30: raise ValueError("Expected 1 to 30 endpoints")
    names=set();result=[]
    for item in data:
        if not isinstance(item,dict) or set(item)!={"name","url"}: raise ValueError("Endpoint requires name and url")
        name=item["name"]
        if not isinstance(name,str) or not name.strip() or name in names or len(name)>80: raise ValueError("Invalid or duplicate endpoint name")
        names.add(name);result.append((name,validate_url(item["url"])))
    return result

def check(name,url,timeout=3):
    validate_url(url)
    if not 0.1<=timeout<=10: raise ValueError("Timeout must be between 0.1 and 10 seconds")
    opener=build_opener(ProxyHandler({}),NoRedirect(),HTTPSHandler(context=ssl.create_default_context()))
    start=time.monotonic()
    status=None;error=None
    try:
        with opener.open(Request(url,method="GET",headers={"User-Agent":"ITTools-health/1.0"}),timeout=timeout) as response:
            status=response.status
            # Header-level availability only; response body is not stored.
    except HTTPError as exc:
        status=exc.code
        exc.close()
        error="HTTP_STATUS"
    except (URLError,TimeoutError,OSError) as exc:
        error=type(exc).__name__
    return {"name":name,"http_status":status,"ok":status is not None and 200<=status<300 and error is None,
            "elapsed_ms":round((time.monotonic()-start)*1000,1),"error":error}
