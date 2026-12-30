"""Small ctypes wrapper around the ngspice shared library that ships with KiCad."""
import ctypes as C
import glob
import os
import re
import string

import numpy as np


class _Vec(C.Structure):
    _fields_ = [("name", C.c_char_p), ("type", C.c_int), ("flags", C.c_short),
                ("real", C.POINTER(C.c_double)), ("comp", C.c_void_p), ("length", C.c_int)]


def find_library():
    """NGSPICE_DLL wins; otherwise look in the usual KiCad folders on every drive."""
    if os.environ.get("NGSPICE_DLL"):
        return os.environ["NGSPICE_DLL"]
    hits = []
    for d in string.ascii_uppercase:
        for pat in (r"KiCad\bin", r"KiCad\*\bin", r"Program Files\KiCad\bin", r"Program Files\KiCad\*\bin"):
            hits += glob.glob(rf"{d}:\{pat}\ngspice.dll")
    hits += glob.glob("/usr/lib/**/libngspice.so*", recursive=True)
    if not hits:
        raise SystemExit("ngspice library not found: install KiCad or set NGSPICE_DLL")
    return hits[0]


class NgSpice:
    def __init__(self):
        path = find_library()
        if hasattr(os, "add_dll_directory"):
            os.add_dll_directory(os.path.dirname(os.path.abspath(path)))
        self.lib = C.CDLL(path)
        self.log = []
        char_t = C.CFUNCTYPE(C.c_int, C.c_char_p, C.c_int, C.c_void_p)
        exit_t = C.CFUNCTYPE(C.c_int, C.c_int, C.c_bool, C.c_bool, C.c_int, C.c_void_p)

        def on_char(s, i, u):
            self.log.append(s.decode(errors="replace"))
            return 0

        def on_exit(status, immediate, quit_, i, u):
            self.log.append("Error: ngspice asked to exit")
            return 0

        self._cb = (char_t(on_char), char_t(lambda s, i, u: 0), exit_t(on_exit))   # keep references alive
        self.lib.ngSpice_Init(*self._cb, None, None, None, None)
        self.lib.ngGet_Vec_Info.restype = C.POINTER(_Vec)
        self.lib.ngGet_Vec_Info.argtypes = [C.c_char_p]
        self.log.clear()
        self.cmd("version")
        m = re.search(r"ngspice-(\d[\w.+-]*)", " ".join(self.log))
        self.version = "ngspice-" + (m.group(1) if m else "(version not reported)")

    def cmd(self, text):
        return self.lib.ngSpice_Command(text.encode())

    def run(self, cir, params, wanted):
        """Run the netlist with its .param values replaced; return {name: numpy array}."""
        with open(cir, encoding="utf-8") as f:
            lines = f.read().splitlines()
        left = {k.upper(): v for k, v in params.items()}
        for i, line in enumerate(lines):
            m = re.match(r"\.param\s+(\w+)\s*=", line, re.I)
            if m and m.group(1).upper() in left:
                lines[i] = f".param {m.group(1)}={left.pop(m.group(1).upper()):.12g}"
        if left:
            raise RuntimeError(f"{cir}: no .param line for {sorted(left)}")
        self.log.clear()
        arr = (C.c_char_p * (len(lines) + 1))(*[x.encode() for x in lines], None)
        failed = self.lib.ngSpice_Circ(arr) or self.cmd("run")
        bad = [x for x in self.log if re.search(r"error|aborted|too small|singular", x, re.I)]
        if failed or bad:
            raise RuntimeError(f"{cir} {params}:\n" + "\n".join(bad or self.log[-20:]))
        out = {}
        for w in wanted:
            p = self.lib.ngGet_Vec_Info(w.encode())
            if not p or p.contents.length < 1:
                raise RuntimeError(f"{cir}: vector {w} missing")
            out[w] = np.ctypeslib.as_array(p.contents.real, (p.contents.length,)).copy()
        self.cmd("destroy all")
        self.cmd("remcirc")
        return out
