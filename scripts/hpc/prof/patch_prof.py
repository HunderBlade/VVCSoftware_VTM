#!/usr/bin/env python3
"""Create the B3 profiling copy of the modified encoder (HPC only)."""
import re, sys
root = sys.argv[1]


def patch(path, edits):
    s = open(path, encoding="utf-8", newline="").read().replace("\r\n", "\n")
    for old, new in edits:
        if s.count(old) != 1:
            sys.exit(f"patch target not unique/found in {path}: {old[:60]!r} (count={s.count(old)})")
        s = s.replace(old, new)
    open(path, "w", encoding="utf-8", newline="\n").write(s)


patch(root + "/source/Lib/EncoderLib/EncCu.cpp", [
    ('#include "CuSplitPredictor.h"\n', '#include "CuSplitPredictor.h"\n#include "ProfTimer.h"\n'),
    ("            CuPredictor::CuFeatures feats = CuPredictor::extractFeatures(pelBuf.buf, pelBuf.stride, blk.width, blk.height, qp);\n"
     "            aiEarlyTerminateNoSplit = CuPredictor::shouldEarlyTerminateNoSplit(feats, (float)m_pcEncCfg->getFastAIQTMTThresh());\n",
     "            {\n            ProfScope _ps(prof().aiNs, prof().aiCalls);\n"
     "            CuPredictor::CuFeatures feats = CuPredictor::extractFeatures(pelBuf.buf, pelBuf.stride, blk.width, blk.height, qp);\n"
     "            aiEarlyTerminateNoSplit = CuPredictor::shouldEarlyTerminateNoSplit(feats, (float)m_pcEncCfg->getFastAIQTMTThresh());\n            }\n"),
])
patch(root + "/source/Lib/EncoderLib/IntraSearch.cpp", [
    ('#include "IntraSearch.h"\n', '#include "IntraSearch.h"\n#include "ProfTimer.h"\n'),
    ("                m_sobelCachedPoc = cs.picture->poc;\n",
     "                m_sobelCachedPoc = cs.picture->poc;\n                static uint64_t _dummyCalls;\n                ProfScope _pf(prof().sobelFrameNs, _dummyCalls);\n"),
    ("              deriveSobelIntraModes(piOrg, qp, bitDepth, m_sobelFrameAvgGrad, testModes);\n",
     "              {\n              ProfScope _pd(prof().sobelNs, prof().sobelCalls);\n"
     "              deriveSobelIntraModes(piOrg, qp, bitDepth, m_sobelFrameAvgGrad, testModes);\n              }\n"),
])
print("patched OK")
