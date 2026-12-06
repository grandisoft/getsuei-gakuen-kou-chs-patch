# -*- coding: utf-8 -*-
"""One-glyph probe: does the engine accept an abc that grew by 56 bytes?"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_v6
build_v6.build("text_00_0-02", os.path.join(HERE, "out", "zh_installed", "text_00_0-02.pac"),
               os.path.join(HERE, "out", "diag1"), diag_one=True)
