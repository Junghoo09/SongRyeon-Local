import song as s, threading,json,http.client, tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    srv=s.ThreadingHTTPServer((s.HOST,0),s.Handler)
    srv.addr=f"{s.HOST}:{srv.server_port}"
    srv.db=s.dbopen(Path(tmp)/"test.db")
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    def req(data=None,code=200,origin=None):
        c=http.client.HTTPConnection(s.HOST,srv.server_port,timeout=150)
        if data is None:
            c.request("GET","/")
            r=c.getresponse()
            assert s.TOKEN in r.read().decode()
            return
        c.request("POST","/api",json.dumps(data),{"Origin":origin or "http://"+srv.addr,"X-Song":s.TOKEN})
        r=c.getresponse()
        v=json.load(r)
        assert r.status==code,v
        return v
    req()
    req(dict(op="state"),403,"https://example.org")
    req(dict(op="save",name="demo.txt",text="파란등대의 상징은 민트색 나무다."))
    assert req(dict(op="state"))["docs"]==[["demo.txt",1]]
    r=req(dict(op="ask",model="qwen3:14b",memory=True,strict=True,q="파란등대의 상징은?"))
    print(r)
    assert "민트" in r["answer"] and r["refs"][0][0]=="demo.txt"
    req(dict(op="remove",name="demo.txt"))
    assert not req(dict(op="state"))["docs"]
    srv.shutdown()
    srv.server_close()
    srv.db.close()
    print("HTTP PASS")

