# -*- coding: utf-8 -*-
"""Check the inserted-record build: nothing original may move, block must be intact."""
import os, sys, struct
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.join(HERE,"patch_project"))
import numpy as np
import build_baked as bb
from patch_tools import parse_fpac
GAME=os.path.dirname(HERE); REL="data/story/text/jpn"
NAMES=["text_00_0-02","text_00_0-03","text_00_0-04","text_10_1-01","text_10_1-02","text_10_1-04","text_10_1-08"]
def blobs(p):
    raw=open(p,"rb").read(); info=parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}
ok=True
for nm in NAMES:
    o=blobs(os.path.join(GAME,"_zh_patch_backup",REL,nm+".pac"))
    n=blobs(os.path.join(HERE,"out","shift",nm+".pac"))
    fo=bb.Font(o["font.abc"],o["font.hip"]); fn=bb.Font(n["font.abc"],n["font.hip"])
    probs=[]
    if (fn.he, fn.rs)!=(fo.he, fo.rs): probs.append("layout moved he/rs")
    if (fn.aw,fn.ah)!=(fo.aw,fo.ah): probs.append("atlas %dx%d"%(fn.aw,fn.ah))
    if n["font.abc"][:fo.he]!=o["font.abc"][:fo.he]: probs.append("header changed")
    refs=[g for g in sorted(fo._refs()) if g>0]; mx=max(refs)
    grew=(fn.ah!=fo.ah)
    for g in range(0, mx+1):
        a=o["font.abc"][fo.rs+g*24:fo.rs+g*24+24]; b=n["font.abc"][fn.rs+g*24:fn.rs+g*24+24]
        if not grew and a!=b: probs.append("record %d changed"%g); break
        if grew:
            qa=np.frombuffer(a,"<f4",4); qb=np.frombuffer(b,"<f4",4)
            if not np.allclose(qa[[1,3]], qb[[1,3]]*2, atol=1e-6) or not np.allclose(qa[[0,2]],qb[[0,2]],atol=1e-6):
                probs.append("record %d not just rescaled"%g); break
            if a[16:]!=b[16:]: probs.append("record %d tail changed"%g); break
    # trailing block preserved at its new position
    tr_old=o["font.abc"][fo.rs+(mx+1)*24:]
    nins=fn.count-fo.count
    tr_new=n["font.abc"][fn.rs+(mx+1+nins)*24:]
    if tr_old!=tr_new: probs.append("trailing block differs (%d vs %d)"%(len(tr_old),len(tr_new)))
    hi=[int(v) for v in fn.table if int(v)>=fo.count]
    print("%-14s count %d->%d (+%d)  atlas %dx%d  out-of-old-range gids=%d  %s"
          %(nm,fo.count,fn.count,nins,fn.aw,fn.ah,len(hi),"OK" if not probs else probs[:3]))
    ok = ok and not probs
print("ALL OK" if ok else "PROBLEMS")
