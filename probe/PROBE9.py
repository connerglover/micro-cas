# PROBE9: how long the installed MicroCAS (1.2.0 or later) takes. It runs CAS
# itself, unchanged, with a stand-in for ti_system whose wait_key hands out
# the keys below, and prints the times when CAS has quit. CAS and its packs
# must be installed. Nothing on the calculator changes.
# Run from a fresh shell: run PROBE9, press nothing, and photograph the last
# screen. How to read the lines: probe/README.md.
# Device rules: Python 3.4 subset, ASCII only, printed lines <= 30 chars.
import gc
import sys
import time
import ti_system as TS

# (label, key codes); ENTER is pressed after each but "key", which is typing
# alone. tests/test_probes.py checks the codes against these texts:
# 2+3; integrate(x^2*sin(3*x)/(x+1),x) and CLEAR, twice; expand((x+1)^12);
# integrate(x^2,x), twice; limit(sin(3*x)/x,x,0); sum(k^2,k,1,100)
I = "31 61 31 71 31 82 31 52 31 54 31 75 31 41 31 82 31 52 63 32 61 "
T = I + "65 52 94 65 32 64 55 63 32 85 92 64 62 32 64 45 "
I += "62 32 64"
RUN = [("2+3", "93 85 94"),
       ("key", T + T),
       ("expand", "31 52 32 31 73 31 41 31 71 31 51 63 63 32 85 92 64 51 "
        "92 93 26 64"),
       ("integ", I),
       ("again", I),
       ("limit", "31 64 31 61 31 65 31 61 31 82 63 52 94 65 32 64 55 32 62 "
        "32 62 102 64"),
       ("sum", "31 81 31 83 31 65 63 31 63 61 62 31 63 62 92 62 92 102 102 "
        "64")]
OUT = []                       # (label, ms)
KEYS = []                      # the keys that are left of this entry, last first
CLK, SC = time.time, 1000.0
for _n in ("monotonic", "perf_counter"):
    if hasattr(time, _n):
        CLK = getattr(time, _n)
        break
else:
    if hasattr(time, "ticks_ms"):
        CLK, SC = time.ticks_ms, 1.0
# start of the running key; which key it is (0 none, 1 typed, 2 ENTER); entry;
# ms, longest and number of the keys of "key"; collection ms; bytes free
S = [CLK(), 0, -1, 0.0, 0.0, 0, -1, -1]


def wait_key():
    ms = (CLK() - S[0]) * SC   # what CAS did since it got the last key
    if S[2] < 0:
        OUT.append(("start", ms))
    elif S[1] == 2:
        OUT.append((RUN[S[2]][0], ms))
    elif RUN[S[2]][0] == "key":
        S[3] += ms
        S[4] = max(S[4], ms)
        S[5] += 1
    if not KEYS and (S[1] == 2 or S[2] < 0 or RUN[S[2]][0] == "key"):
        S[2] += 1              # the next entry
        if S[2] < len(RUN):
            KEYS.extend([int(k) for k in RUN[S[2]][1].split()])
            KEYS.reverse()
        elif S[2] == len(RUN):
            gc.collect()       # with CAS in the heap
            t = CLK()
            gc.collect()
            S[6] = (CLK() - t) * SC
            S[7] = gc.mem_free()
            RUN.append(("end", ""))
            KEYS.extend((22, 21))              # 2nd MODE: quit
        else:
            return TS.wait_key()               # CAS did not quit: the user
        S[1] = 0
    k = KEYS.pop() if KEYS else 105
    S[1] = 2 if k == 105 else 1
    S[0] = CLK()
    return k


class Keys(object):
    pass


M = Keys()
M.wait_key = wait_key
M.escape = TS.escape           # the native function: no frame of its own
sys.modules["ti_system"] = M
R = "ok"
try:
    import CAS
except BaseException as e:
    R = "E:" + type(e).__name__
sys.modules["ti_system"] = TS
print("PROBE9 v1 %s thr %s" % (R[:14], "Y" if hasattr(gc, "threshold") else "N"))
print("hash %d gc %d free %d" % (hash("a") % 1000000, S[6], S[7]))
if S[5]:
    print("key %d max %d n %d" % (S[3] / S[5], S[4], S[5]))
_n = ""
for _p in OUT:                 # two to a line
    _p = "%s %d" % _p
    if _n:
        print(_n + ", " + _p)
        _n = ""
    else:
        _n = _p
print(_n or "-")
print("== PROBE9 end: photo ==")
