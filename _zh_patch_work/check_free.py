# -*- coding: utf-8 -*-
"""Structural check for the pocket build: nothing the engine already uses may move."""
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
    n=blobs(os.path.join(HERE,"out","free",nm+".pac"))
    fo=bb.Font(o["font.abc"],o["font.hip"]); fn=bb.Font(n["font.abc"],n["font.hip"])
    probs=[]
    if len(n["font.abc"])!=len(o["font.abc"]): probs.append("abc size %d->%d"%(len(o["font.abc"]),len(n["font.abc"])))
    if fn.rs!=fo.rs or fn.he!=fo.he: probs.append("layout moved")
    if (fn.aw,fn.ah)!=(fo.aw,fo.ah): probs.append("atlas %dx%d"%(fn.aw,fn.ah))
    if n["font.abc"][:fo.he]!=o["font.abc"][:fo.he]: probs.append("header changed")
    grown=(fn.aw,fn.ah)!=(fo.aw,fo.ah)
    mx=max(g for g in fo._refs() if g>0)
    for g in range(0, mx+1) if not grown else range(0,0):
        a=o["font.abc"][fo.rs+g*24:fo.rs+g*24+24]; b=n["font.abc"][fn.rs+g*24:fn.rs+g*24+24]
        if a!=b and np.abs(np.frombuffer(a,"<f4",4)-np.frombuffer(b,"<f4",4)).max()>1e-6:
            probs.append("record %d moved"%g); break
    hi=[int(v) for v in fn.table if int(v)>=fo.count]
    if hi: probs.append("out-of-array gids: %d"%len(hi))
    diff=(fn.img[:fo.ah,:fo.aw]!=fo.img).sum()
    print("%-14s count %d->%d  atlas %dx%d  changed px %d  %s"
          %(nm,fo.count,fn.count,fn.aw,fn.ah,diff,"OK" if not probs else probs[:3]))
    ok = ok and not probs
print("ALL OK" if ok else "PROBLEMS")
