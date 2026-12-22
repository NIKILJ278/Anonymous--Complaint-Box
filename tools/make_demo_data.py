"""Build ccb/server/demo_data.json: realistic dummy complaints for demos and videos.

    python tools/make_demo_data.py

Creates 24 throwaway student keys (their private keys are discarded after signing, so
nobody can ever act as them), signs every complaint, endorsement and follow-up answer
with real LSAG signatures over that ring, and writes an ordered list of events. The
complaint server replays the file into an empty database at start-up in DEMO_MODE
(ccb/server/demo_seed.py), so the board, the committee queue and the Verify page all
show the same, fully verifiable history on every cold start.
"""
import datetime as dt
import hashlib
import json
import os
import secrets
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from ccb import client_core as core  # noqa: E402
from ccb.crypto import curve, lsag  # noqa: E402

OUT = os.path.join(ROOT, "ccb", "server", "demo_data.json")
N_STUDENTS = 24
D = dt.date


def ev_hash(name):
    return hashlib.sha256(b"demo-evidence:" + name.encode()).hexdigest()


# status: final status. endorse: number of endorsements. decided: day of committee decision(s).
COMPLAINTS = [
    # ---------------- closed_upheld
    dict(day=D(2026, 10, 6), cat="ragging", target="senior:CLUB-ROBOTICS", role="senior", when="2026-10-03", where="hostel", wit="yes",
         text="Three seniors from the robotics club called first-year students to the hostel terrace after 11 pm and made us do push-ups for an hour. They took two phones and said we would not get club membership if we told anyone. Four of us were there.",
         status="closed_upheld", endorse=5, evidence="terrace_photo.jpg", q=("Did this happen more than once?", "Yes, it happened again on 5 October in the same place."), decided=[D(2026, 10, 12), D(2026, 10, 20)]),
    dict(day=D(2026, 10, 9), cat="bribe", target="staff:ADM-101", role="staff", when="this_week", where="office", wit="yes",
         text="The admissions office clerk asked for Rs. 500 to process my migration certificate quickly and said otherwise it would take a month. My friend was asked for the same amount for a bonafide certificate.",
         status="closed_upheld", endorse=4, evidence="payment_screenshot.png", decided=[D(2026, 10, 15), D(2026, 10, 27)]),
    dict(day=D(2026, 10, 14), cat="safety", target="other:CANTEEN", role="other", when="this_month", where="canteen", wit="yes",
         text="The gas cylinder in the main canteen kitchen is kept right next to the open stove and the pipe is visibly cracked. Students sitting near the counter could smell gas on two days this week.",
         status="closed_upheld", endorse=6, decided=[D(2026, 10, 18), D(2026, 10, 22)]),
    dict(day=D(2026, 11, 3), cat="harassment", target="staff:SEC-401", role="staff", when="this_week", where="other", wit="no",
         text="A security guard on the night shift at the girls' hostel gate makes personal comments about our clothes whenever we come back from the library after 9 pm. Several of us have started avoiding the library in the evening because of this.",
         status="closed_upheld", endorse=5, decided=[D(2026, 11, 8), D(2026, 11, 19)]),
    dict(day=D(2026, 11, 10), cat="unfair_marks", target="teacher:MA-003", role="teacher", when="this_month", where="classroom", wit="yes",
         text="In the Maths internal test, answers that were exactly the same got different marks for different students. When we asked, we were told re-evaluation is not allowed. We have photos of six answer sheets showing this.",
         status="closed_upheld", endorse=4, evidence="answer_sheets.pdf", decided=[D(2026, 11, 16), D(2026, 11, 28)]),

    # ---------------- closed_not_upheld
    dict(day=D(2026, 10, 7), cat="unfair_marks", target="teacher:CS-042", role="teacher", when="this_week", where="classroom", wit="unknown",
         text="I think my lab record marks were cut because I submitted one day late, even though the deadline was not announced clearly.",
         status="closed_not_upheld", endorse=3, q=("Was the deadline posted on the class notice board or the LMS?", "It was on the LMS, but I did not check it in time."), decided=[D(2026, 10, 13), D(2026, 10, 21)]),
    dict(day=D(2026, 10, 20), cat="other", target="staff:LIB-022", role="staff", when="this_month", where="library", wit="no",
         text="The library desk staff did not allow me to take a reference book home for the weekend.",
         status="closed_not_upheld", endorse=3, decided=[D(2026, 10, 26), D(2026, 11, 2)]),
    dict(day=D(2026, 11, 4), cat="other", target="organizer:FEST-2026", role="organizer", when="this_month", where="other", wit="yes",
         text="The fest organising team gave the main stage slot to another college band even though our band registered first.",
         status="closed_not_upheld", endorse=3, decided=[D(2026, 11, 10), D(2026, 11, 18)]),
    dict(day=D(2026, 11, 17), cat="unfair_marks", target="teacher:EC-007", role="teacher", when="this_week", where="lab", wit="unknown",
         text="My viva marks in the Electronics lab feel too low compared to my friends who gave similar answers.",
         status="closed_not_upheld", endorse=3, decided=[D(2026, 11, 23), D(2026, 12, 2)]),

    # ---------------- under_investigation
    dict(day=D(2026, 11, 12), cat="harassment", target="teacher:ME-019", role="teacher", when="this_month", where="lab", wit="yes",
         text="During the Mechanical workshop sessions, one faculty member repeatedly makes jokes about female students not being able to handle machines, in front of the whole batch. It is humiliating and some students have stopped asking doubts.",
         status="under_investigation", endorse=6, q=("Can you tell us which workshop batch and day of the week?", "Batch B2, every Tuesday afternoon."), decided=[D(2026, 11, 20)]),
    dict(day=D(2026, 11, 19), cat="bribe", target="staff:EXM-204", role="staff", when="this_week", where="office", wit="yes",
         text="Someone in the examination section is offering to 'adjust' revaluation results for Rs. 2000 per subject. Two students in my class have received WhatsApp messages about this.",
         status="under_investigation", endorse=5, evidence="whatsapp_chat.png", decided=[D(2026, 11, 25)]),
    dict(day=D(2026, 11, 24), cat="ragging", target="senior:CLUB-ROBOTICS", role="senior", when="this_week", where="canteen", wit="yes",
         text="ರೊಬೊಟಿಕ್ಸ್ ಕ್ಲಬ್‌ನ ಕೆಲವು ಸೀನಿಯರ್‌ಗಳು ಕ್ಯಾಂಟೀನ್‌ನಲ್ಲಿ ಮೊದಲ ವರ್ಷದ ವಿದ್ಯಾರ್ಥಿಗಳಿಂದ ಹಣ ಕೇಳುತ್ತಿದ್ದಾರೆ. ಕೊಡದಿದ್ದರೆ ಬೆದರಿಸುತ್ತಾರೆ.",
         lang="kn", status="under_investigation", endorse=4, decided=[D(2026, 12, 1)]),
    dict(day=D(2026, 12, 2), cat="safety", target="staff:HST-310", role="staff", when="this_week", where="hostel", wit="yes",
         text="The fire extinguishers on all floors of Hostel Block B expired in 2024 and the emergency exit on the second floor is locked with a padlock at night. The warden was informed verbally but nothing changed.",
         status="under_investigation", endorse=5, decided=[D(2026, 12, 8)]),

    # ---------------- actionable (waiting for the committee)
    dict(day=D(2026, 12, 3), cat="harassment", target="teacher:CS-011", role="teacher", when="this_week", where="classroom", wit="yes",
         text="In the Data Structures class, the professor regularly mocks students who ask questions, calling them 'useless' in front of everyone. Many of us are now afraid to ask anything in class.",
         status="actionable", endorse=4),
    dict(day=D(2026, 12, 4), cat="bribe", target="staff:HST-310", role="staff", when="this_month", where="hostel", wit="yes",
         text="हॉस्टल ब्लॉक B में अच्छा कमरा देने के लिए वार्डन के ऑफिस में 1000 रुपये मांगे गए। जिन्होंने पैसे नहीं दिए उन्हें सबसे खराब कमरे मिले।",
         lang="hi", status="actionable", endorse=3),
    dict(day=D(2026, 12, 7), cat="safety", target="other:COLLEGE-BUS", role="other", when="this_week", where="bus", wit="yes",
         text="The driver of college bus route 7 uses his phone while driving on the ring road almost every morning. On Monday he nearly hit a two-wheeler near Banashankari signal.",
         status="actionable", endorse=5, evidence="bus_video.mp4"),
    dict(day=D(2026, 12, 9), cat="ragging", target="other:HOSTEL-BLOCK-C", role="senior", when="this_week", where="hostel", wit="yes",
         text="Second-year students in Hostel Block C are forcing first-years to wash their clothes and clean their rooms every Sunday. Those who refuse are locked out of the common room.",
         status="actionable", endorse=4),
    dict(day=D(2026, 12, 11), cat="unfair_marks", target="staff:EXM-204", role="staff", when="this_week", where="office", wit="unknown",
         text="Our revaluation results were published, but at least eight students got exactly the same marks as before, even where totalling mistakes were clearly visible on the photocopy.",
         status="actionable", endorse=3, evidence="photocopy_marks.pdf"),
    dict(day=D(2026, 12, 14), cat="other", target="staff:LIB-022", role="staff", when="this_week", where="library", wit="yes",
         text="The library has been closing at 6 pm instead of 8 pm for the last two weeks during exam preparation time, without any notice on the board.",
         status="actionable", endorse=3),

    # ---------------- pending (need more endorsements or the waiting period)
    dict(day=D(2026, 12, 12), cat="harassment", target="other:CANTEEN", role="other", when="this_week", where="canteen", wit="yes",
         text="One of the canteen staff shouts at students and pushes the trays when we ask for change. It happened to me and my friend on Thursday.",
         status="pending", endorse=2),
    dict(day=D(2026, 12, 15), cat="safety", target="other:LAB-WIRING", role="other", when="today", where="lab", wit="yes",
         text="In the Electrical lab, two switchboards have exposed wires and one socket sparks when we plug in the soldering iron. The lab assistant said to just avoid that socket.",
         status="pending", endorse=2, evidence="socket_photo.jpg"),
    dict(day=D(2026, 12, 16), cat="ragging", target="senior:CLUB-ROBOTICS", role="senior", when="this_week", where="online", wit="no",
         text="Seniors in a WhatsApp group are posting edited photos of first-year students and making fun of them. They removed students who complained.",
         status="pending", endorse=1),
    dict(day=D(2026, 12, 17), cat="unfair_marks", target="teacher:CS-042", role="teacher", when="this_week", where="classroom", wit="unknown",
         text="Assignment marks were given only to students who attended the extra Saturday class, even though attendance was supposed to be optional.",
         status="pending", endorse=2),
    dict(day=D(2026, 12, 18), cat="bribe", target="organizer:FEST-2026", role="organizer", when="this_week", where="other", wit="yes",
         text="ಫೆಸ್ಟ್ ಸ್ಟಾಲ್‌ಗಳಿಗೆ ಅಧಿಕೃತ ಶುಲ್ಕಕ್ಕಿಂತ ಹೆಚ್ಚು ಹಣವನ್ನು ನಗದು ರೂಪದಲ್ಲಿ ಕೇಳುತ್ತಿದ್ದಾರೆ. ರಸೀದಿ ಕೊಡುತ್ತಿಲ್ಲ.",
         lang="kn", status="pending", endorse=1),
    dict(day=D(2026, 12, 18), cat="other", target="other:WIFI", role="other", when="this_month", where="hostel", wit="unknown",
         text="Hostel Wi-Fi has been down every night after 10 pm for three weeks. We have complained to the hostel office many times but there is no response.",
         status="pending", endorse=2),
    dict(day=D(2026, 12, 19), cat="harassment", target="teacher:EC-007", role="teacher", when="today", where="lab", wit="yes",
         text="लैब में एक फैकल्टी सदस्य छात्रों के सामने उनकी जाति के बारे में टिप्पणी करते हैं। कई छात्र इससे परेशान हैं।",
         lang="hi", status="pending", endorse=0),
    dict(day=D(2026, 12, 20), cat="safety", target="other:PARKING", role="other", when="this_week", where="other", wit="no",
         text="The street lights in the back parking lot have not worked for a month. It is completely dark after 6 pm and students walking to the bus stop feel unsafe.",
         status="pending", endorse=1),
    dict(day=D(2026, 12, 21), cat="other", target="other:WATER", role="other", when="today", where="hostel", wit="unknown",
         text="The drinking water purifier on the third floor of the hostel has a red warning light on and the water tastes salty.",
         status="pending", endorse=0),

    # ---------------- escrowed (released only if a second student reports the same person)
    dict(day=D(2026, 12, 10), cat="harassment", target="other:SPORTS-COACH", role="other", when="this_month", where="sports_ground", wit="no",
         text="The sports coach asked me to come to the equipment room alone after practice to discuss team selection and made me uncomfortable. I am scared to report this openly.",
         status="escrowed", endorse=0, escrow=True),
    dict(day=D(2026, 12, 13), cat="bribe", target="other:ID-CARD-SECTION", role="staff", when="this_week", where="office", wit="no",
         text="I was asked for money at the ID card section to correct a spelling mistake in my name on the ID card.",
         status="escrowed", endorse=0, escrow=True),
]


def main():
    keys = [core.keygen() for _ in range(N_STUDENTS)]
    xs = [k["x"] for k in keys]
    members = sorted(k["public_key"] for k in keys)
    ring = [curve.point_from_hex(h) for h in members]
    rhash = lsag.ring_hash(ring)
    from ccb.ml.model import score

    used_round, used_target = set(), set()
    events = []
    order = 0

    def pick_author(rec):
        for i in range(N_STUDENTS):
            r = (i, rec["round_id"])
            t = (i, rec["target_id"], rec["semester"])
            if r not in used_round and t not in used_target:
                used_round.add(r); used_target.add(t)
                return i
        raise SystemExit("not enough demo students")

    for n, c in enumerate(COMPLAINTS):
        rec = core.make_record(c["target"], c["text"], category=c["cat"], escrow=c.get("escrow", False), day=c["day"],
                               role=c["role"], when=c["when"], where=c["where"], witnesses=c["wit"], lang=c.get("lang", "en"),
                               evidence_hash=ev_hash(c["evidence"]) if c.get("evidence") else None)
        a = pick_author(rec)
        signed = core.sign_complaint(rec, members, rhash, 3, xs[a])
        cid, sig = signed["complaint_id"], signed["signature"]
        plain = {k: v for k, v in rec.items() if k != "committee_only"}
        plain["has_committee_only"] = False
        s = score(plain)
        events.append(dict(t=str(c["day"]), o=order, kind="complaint", id=cid, record=rec, sig=sig,
                           status="escrowed" if c.get("escrow") else "pending",
                           priority=s["priority"], reasons=s["reasons"], model_version=s["model_version"]))
        order += 1
        others = [i for i in range(N_STUDENTS) if i != a]
        secrets.SystemRandom().shuffle(others)
        for k in range(c["endorse"]):
            e = core.sign_endorse(cid, members, rhash, 3, xs[others[k]])
            d = c["day"] + dt.timedelta(days=min(k, 2))
            events.append(dict(t=str(d), o=order, kind="endorsement", id=cid, sig=e["signature"]))
            order += 1
        st = c["status"]
        decided = c.get("decided", [])
        if st in ("actionable", "under_investigation", "closed_upheld", "closed_not_upheld"):
            d = c["day"] + dt.timedelta(days=3)
            events.append(dict(t=str(d), o=order, kind="status", id=cid, status="actionable", corroborated=True)); order += 1
        if c.get("q"):
            q_text, ans = c["q"]
            qd = (decided[0] if decided else c["day"] + dt.timedelta(days=4))
            q_id = hashlib.sha256(b"demo-q" + cid.encode()).hexdigest()[:16]
            events.append(dict(t=str(qd), o=order, kind="question", id=cid, q_id=q_id, question=q_text)); order += 1
            if ans:
                f = core.sign_followup(cid, q_id, ans, members, rhash, 3, xs[a])
                events.append(dict(t=str(qd + dt.timedelta(days=1)), o=order, kind="answer", id=cid, q_id=q_id,
                                   text=ans, sig=f["signature"])); order += 1
        if st in ("under_investigation", "closed_upheld", "closed_not_upheld"):
            events.append(dict(t=str(decided[0]), o=order, kind="status", id=cid, status="under_investigation")); order += 1
        if st in ("closed_upheld", "closed_not_upheld"):
            events.append(dict(t=str(decided[1]), o=order, kind="status", id=cid, status=st)); order += 1
        print(f"{n + 1:2}/{len(COMPLAINTS)} {c['cat']:13} {st:20} {cid}", flush=True)

    events.sort(key=lambda e: (e["t"], e["o"]))
    for e in events:
        e.pop("o")
    json.dump({"note": "Dummy demo data. Private keys of these 24 demo students were discarded.",
               "ring": members, "events": events}, open(OUT, "w"), ensure_ascii=False, indent=1)
    print("wrote", OUT, len(events), "events")


if __name__ == "__main__":
    main()
