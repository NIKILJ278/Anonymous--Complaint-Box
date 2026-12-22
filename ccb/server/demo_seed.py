"""Load the dummy demo history (demo_data.json) into an empty complaint database.

Only used in DEMO_MODE, and only when the database has no complaints yet, so a real
deployment never gets demo data. Everything in the file was signed with real LSAG
signatures over the 24 demo keys (see tools/make_demo_data.py); here it is only
replayed in order, so start-up stays fast. Chain hashes are computed here exactly as
the live server computes them, so the Verify page checks the whole history.
"""
import datetime as dt
import json
import os

from . import policy

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo_data.json")


def load_demo(store, path=PATH):
    if not os.path.exists(path):
        return 0
    with store.lock:
        if store.one("select count(*) from complaint")[0]:
            return 0
        data = json.load(open(path, encoding="utf-8"))
        for pk in data["ring"]:
            store.run("insert or ignore into ring values(?)", pk)
        for e in data["events"]:
            day = dt.date.fromisoformat(e["t"])
            k, cid = e["kind"], e["id"]
            if k == "complaint":
                for ctx, img in e["sig"]["key_images"].items():
                    store.run("insert or ignore into image values(?,?)", ctx, img)
                store.run("insert into complaint(id,record,sig,status,priority,reasons,model_version,duplicate) "
                          "values(?,?,?,?,?,?,?,0)", cid, json.dumps(e["record"], ensure_ascii=False),
                          json.dumps(e["sig"]), e["status"], e["priority"], json.dumps(e["reasons"]), e["model_version"])
                store.append("complaint", cid, e["record"], e["sig"], day)
            elif k == "endorsement":
                c = f"endorse:{cid}"
                store.run("insert or ignore into image values(?,?)", c, e["sig"]["key_images"][c])
                store.append("endorsement", cid, {"complaint_id": cid}, e["sig"], day)
            elif k == "status":
                policy.set_status(store, cid, e["status"], day, corroborated=e.get("corroborated"))
            elif k == "question":
                store.run("insert into followup values(?,?,?,?)", e["q_id"], cid, e["question"], str(day))
                store.append("followup", cid, {"q_id": e["q_id"], "question": e["question"]}, {}, day)
            elif k == "answer":
                store.run("insert into answer values(?,?,?,?)", e["q_id"], e["text"], json.dumps(e["sig"]), str(day))
                store.append("followup", cid, {"q_id": e["q_id"], "answer": e["text"]}, e["sig"], day)
        return sum(1 for e in data["events"] if e["kind"] == "complaint")
