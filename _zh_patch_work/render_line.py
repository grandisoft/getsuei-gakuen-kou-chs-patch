# -*- coding: utf-8 -*-
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.join(HERE,"patch_project"))
import numpy as np
from PIL import Image
import build_baked as bb
from patch_tools import parse_fpac, is_clean_japanese
GAME=os.path.dirname(HERE); REL="data/story/text/jpn"
def blobs(p):
    raw=open(p,"rb").read(); info=parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}
def lines(nm, count=6, outdir=os.environ.get("OUTDIR","out/v6")):
    o=blobs(os.path.join(GAME,"_zh_patch_backup",REL,nm+".pac"))
    n=blobs(os.path.join(HERE,outdir,nm+".pac"))
    f=bb.Font(n["font.abc"],n["font.hip"])
    op=o["string.atf"].decode("utf-16le","replace").split("\x00")
    zp=n["string.atf"].decode("utf-16le","replace").split("\x00")
    sel=[k for k in range(len(zp)) if len(zp[k])>3 and op[k]!=zp[k] and is_clean_japanese(op[k])][:count]
    H=52; W=760
    canvas=np.zeros((H*len(sel),W),np.uint8)
    for r,k in enumerate(sel):
        x=0
        for ch in zp[k].replace("\r\n",""):
            g=f.gid(ch); rect=f._rect(g)
            if rect is None: x+=12; continue
            sub=f.img[rect[1]:rect[3],rect[0]:rect[2]]
            w=sub.shape[1]
            if x+w<=W: canvas[r*H:r*H+sub.shape[0], x:x+w]=sub
            x+=w
    p=os.path.join(HERE,"line_%s.png"%nm.replace("/","_"))
    Image.fromarray(canvas).save(p); return p
print(lines(sys.argv[1] if len(sys.argv)>1 else "text_00_0-02"))
