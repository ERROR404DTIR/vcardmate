#!/usr/bin/env python3
"""Inspect and deduplicate exported vCard address books."""
import argparse, csv, json, re, sys
from pathlib import Path

def unescape(value):
    return value.replace("\\n"," ").replace("\\N"," ").replace("\\, ",", ").replace("\\,",",").replace("\\;",";").replace("\\\\","\\").strip()

def parse_vcards(text):
    lines=[]
    for line in text.replace("\r\n","\n").replace("\r","\n").split("\n"):
        if line.startswith((" ","\t")) and lines: lines[-1]+=line[1:]
        else: lines.append(line)
    cards=[]; card=None
    for line in lines:
        if line.upper()=="BEGIN:VCARD": card={}; continue
        if line.upper()=="END:VCARD":
            if card is not None: cards.append(card)
            card=None; continue
        if card is None or ":" not in line: continue
        head,value=line.split(":",1); key=head.split(";",1)[0].split(".",1)[0].upper()
        if key in {"FN","N","EMAIL","TEL","ORG","TITLE"}:
            card.setdefault(key,[]).append(unescape(value))
    return cards

def norm_phone(value): return re.sub(r"\D","",value)
def identity(card):
    emails=[x.casefold() for x in card.get("EMAIL",[]) if x.strip()]
    phones=[norm_phone(x) for x in card.get("TEL",[]) if norm_phone(x)]
    return ("email",emails[0]) if emails else (("phone",phones[0]) if phones else None)

def analyze(cards):
    seen={}; duplicates=[]; contacts=[]
    for i,c in enumerate(cards,1):
        name=(c.get("FN") or [""])[0]
        key=identity(c)
        if key and key in seen: duplicates.append({"first":seen[key],"duplicate":i,"name":name,"key":key[1]})
        elif key: seen[key]=i
        contacts.append({"name":name,"emails":c.get("EMAIL",[]),"phones":c.get("TEL",[]),"organization":(c.get("ORG") or [""])[0]})
    return {"count":len(cards),"duplicates":duplicates,"contacts":contacts}

def self_test():
    data="BEGIN:VCARD\nFN:Alex\nEMAIL:alex@example.test\nEND:VCARD\nBEGIN:VCARD\nFN:Alex 2\nEMAIL:Alex@example.test\nEND:VCARD"
    r=analyze(parse_vcards(data))
    assert r["count"]==2 and len(r["duplicates"])==1
    assert norm_phone("+1 (202) 555-0100")=="12025550100"
    print("Self-test passed.")

def main():
    p=argparse.ArgumentParser(description="Inspect vCard files and find duplicate contacts")
    p.add_argument("file",nargs="?",type=Path); p.add_argument("--csv",type=Path)
    p.add_argument("--json",action="store_true"); p.add_argument("--self-test",action="store_true"); a=p.parse_args()
    if a.self_test: self_test(); return 0
    if not a.file: p.error("provide a .vcf file")
    try: result=analyze(parse_vcards(a.file.read_text(encoding="utf-8-sig")))
    except OSError as e: print(f"vcardmate: {e}",file=sys.stderr); return 2
    if a.csv:
        with a.csv.open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=["name","emails","phones","organization"]); w.writeheader()
            for c in result["contacts"]: w.writerow({**c,"emails":"; ".join(c["emails"]),"phones":"; ".join(c["phones"])})
    print(json.dumps(result,ensure_ascii=False,indent=2) if a.json else
          f'{result["count"]} contacts · {len(result["duplicates"])} duplicate(s)')
    return 0
if __name__=="__main__": raise SystemExit(main())
