import song as s, json, tempfile
from pathlib import Path
def test():
 with tempfile.TemporaryDirectory() as t:
    path=Path(t)/"test.db"
    db=s.dbopen(path)
    def call(op,**kw):return s.run(db,dict(op=op,**kw))
    m="qwen3:14b"
    print(call("state"),flush=True)
    for name,txt in [("등대","파란등대 모임 암호는 별사탕이고 모임 장소는 호수 공원이다."),("별","은하수 동아리 회장은 지민이다.")]:
        call("save",name=name,text=txt)
    assert call("save",name="또",text=txt)["duplicate"]
    db.close()
    db=s.dbopen(path)
    def ask(q):
        r=call("ask",model=m,q=q,memory=True,strict=True)
        print(json.dumps(r,ensure_ascii=False),flush=True)
        return r["answer"]
    assert "별사탕" in ask("파란등대 모임 암호가 뭐야?")
    assert "호수" in ask("거기 모임 장소는?")
    call("save",name="등대",text="파란등대 모임 암호는 구름빵이다.",replace=True)
    assert not any(s.sessions.values())
    assert "구름빵" in ask("파란등대 모임 암호가 뭐야?")
    call("remove",name="등대")
    assert not any(s.sessions.values()) and len(call("state")["docs"])==1
    assert "구름빵" not in ask("파란등대 모임 암호가 뭐야?")
    db.close()
    print("PASS",flush=True)
test()

