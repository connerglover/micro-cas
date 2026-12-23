# PROBE8 v2: the time of one archive import (a fixed part and a part per KB,
# first import and re-import), the free heap, the largest block and the time
# of a collection, and what ti_system.store_list / recall_list keep.
# MicroCAS 1.3.0 or the build after it must be installed: the sizes below are
# the bytes of the packs after 1.3.0, whose own are up to 6 % larger.
# Run from a fresh shell: run PROBE8. Nothing on the calculator changes
# except the list PROB8, and the screen asks before it is written.
# Each page ends with "-- pN: screenshot, key --": take a screenshot, then
# press any key. How to read the lines: probe/README.md.
# Device rules: Python 3.4 subset, ASCII only, printed lines <= 30 chars.
import gc
try:
    F0 = gc.mem_free()         # before anything else is imported
except AttributeError:         # desktop dry run
    F0 = 0
import sys
try:
    import ti_system as TS
except ImportError:
    TS = None
if TS is not None:
    _wk = TS.wait_key
else:                          # desktop dry run: never wait
    def _wk():
        return 0

# (pack, bytes). BASE loads in this order and stays; a pack of PACKS imports
# only BASE and defines functions and constants, so its time is the import's.
# The sizes are out of order, so that a drift does not look like a size cost.
BASE = (("CASK1", 18376), ("CASK2", 16093))
PACKS = (("CASLIM", 8852), ("CASIN2C", 684), ("CASALG", 16785),
         ("CASIN3B", 3517), ("CASSOL", 12548), ("CASIN2", 2230),
         ("CASSTB", 5298))
LN = "PROB8"                   # the only list that is written
MARK = 8008                    # first item of every list this probe stores
LMAX = 2000                    # longest list tried
INTS = (0, 1, -1, 7, -123456, 999999, 2147483647)
FLTS = (("0.5", 0.5), ("-2.75", -2.75), ("0.1", 0.1), ("1/3", 1 / 3),
        ("pi", 3.141592653589793), ("1e-7", 1e-7), ("1.5e10", 1.5e10),
        ("1e99", 1e99))

W = 30                         # characters per printed line
PAGE = 8                       # lines per page; the 9th is the prompt
_n = [0, 0]                    # lines on this page, pages done
SUM = []                       # lines of the last page


def out(s):
    # print s in lines of at most W chars; pause after PAGE lines
    s = str(s)
    while s:
        if len(s) > W:
            j = s[:W + 1].rfind(" ")
            if j < 1:
                j = W
            p = s[:j]
            s = s[j:].lstrip()
            if s:
                s = " " + s
        else:
            p = s
            s = ""
        print(p)
        _n[0] += 1
        if _n[0] >= PAGE:
            page()


def page():
    # end the current page now
    if _n[0]:
        _n[1] += 1
        print("-- p%d: screenshot, key --" % _n[1])
        _wk()
        _n[0] = 0


def clock():
    # (seconds function, scale): monotonic, perf_counter, ticks_ms or time
    import time
    for n in ("monotonic", "perf_counter"):
        if hasattr(time, n):
            return getattr(time, n), 1.0
    if hasattr(time, "ticks_ms"):
        return time.ticks_ms, 0.001
    return time.time, 1.0


CLK, SC = clock()


def err(e):
    return "E:" + type(e).__name__


def free():
    gc.collect()
    gc.collect()
    try:
        return gc.mem_free()
    except AttributeError:     # desktop dry run
        return 0


def big():
    # bytes of the largest bytearray that can be allocated, to 16 bytes
    lo = 0
    hi = free() + 1
    while hi - lo > 16:
        mid = (lo + hi) // 2
        try:
            b = bytearray(mid)
            lo = mid
        except MemoryError:
            hi = mid
        b = None
        gc.collect()
    return lo


def evict(name):
    # as run.unload: without the None values a stale word on the C stack
    # can keep the whole pack alive
    m = sys.modules.get(name)
    if m is None:
        return
    del sys.modules[name]
    for k in dir(m):
        if not k.startswith("__"):
            setattr(m, k, None)
    m = None
    gc.collect()


def timed(name):
    # ms of one import of a pack that is not loaded
    evict(name)
    gc.collect()
    t = CLK()
    __import__(name)
    return (CLK() - t) * SC * 1000.0


def pack(name, size, keep):
    # (size, first ms, mean re-import ms), or None after a failure
    try:
        a = timed(name)
        b = timed(name)
        c = timed(name)
        out("%s %d %d %d %d" % (name, size, a, b, c))
        r = (size, a, (b + c) / 2)
    except BaseException as e:
        out("%s %s" % (name, err(e)))
        keep = 0
        r = None
    if not keep:
        try:                   # a failed import stays in sys.modules
            evict(name)
        except BaseException as e:
            out(" evict " + err(e))
    return r


def fit(lab, pts, k):
    # least squares: ms = fix + kb * KB; off is the worst error in ms
    n = len(pts)
    mx = my = 0.0
    for p in pts:
        mx += p[0] / 1024 / n
        my += p[k] / n
    sxx = sxy = 0.0
    for p in pts:
        d = p[0] / 1024 - mx
        sxx += d * d
        sxy += d * (p[k] - my)
    if n < 3 or sxx == 0:
        s = lab + " too few packs"
    else:
        b = sxy / sxx
        a = my - b * mx
        off = 0.0
        for p in pts:
            off = max(off, abs(p[k] - a - b * p[0] / 1024))
        s = "%s fix %d kb %.1f off %d" % (lab, a, b, off)  #@float-ok
    out(s)
    SUM.append(s)


def t_import():
    out("A import ms. Wait: it can")
    out("take 4 minutes.")
    out("pack bytes first again again")
    try:                       # a name that does not exist: the search only
        t = CLK()
        try:
            __import__("CASNONE")
        except ImportError:
            pass
        a = (CLK() - t) * SC * 1000.0
        __import__("gc")
        t = CLK()
        for i in range(100):
            __import__("gc")
        s = "miss %d held %d" % (a, (CLK() - t) * SC * 10000.0)
    except BaseException as e:
        s = "miss " + err(e)
    out(s)                     # held: us of an import that finds it loaded
    for name, size in BASE:
        if pack(name, size, 1) is None:
            out("no engine: A stops")
            SUM.append("A no engine")
            return
    pts = []
    for name, size in PACKS:
        r = pack(name, size, 0)
        if r is not None:
            pts.append(r)
    fit("A1", pts, 1)
    fit("A2", pts, 2)
    f = free()
    t = CLK()
    gc.collect()
    out("eng gc %d ms" % ((CLK() - t) * SC * 1000.0))
    s = "eng free %d big %d" % (f, big())
    out(s)                     # with BASE loaded
    SUM.append(s)


def trip(v):
    # store [MARK] + v, recall it: ("", items) or (what failed, None).
    # s: store raised, r: recall raised, n: that many items came back
    a = [MARK] + v
    try:
        TS.store_list(LN, a)
    except BaseException as e:
        return "s:" + type(e).__name__, None
    try:
        g = TS.recall_list(LN)
    except BaseException as e:
        return "r:" + type(e).__name__, None
    try:
        if len(g) != len(a):
            return "n:%d" % len(g), None
        return "", g[1:]
    except BaseException as e:
        return "t:" + type(g).__name__, None


def same(v, g):
    # an int is compared as an int: int == float may round the int first
    try:
        if isinstance(v, int):
            return int(g) == v and g == int(g)
        return g == v
    except BaseException:
        return False


def whole(v):
    # "" if the list v comes back with every value exact, else the reason
    why, g = trip(v)
    if why:
        return why
    for i in range(len(v)):
        if not same(v[i], g[i]):
            return "v:%d" % i
    return ""


def t_ints():
    why, g = trip(list(INTS))
    if not why:
        kinds = []
        for i in range(len(INTS)):
            if not same(INTS[i], g[i]):
                why = "%d is %s" % (INTS[i], g[i])
            k = type(g[i]).__name__
            if k not in kinds:
                kinds.append(k)
        if not why:
            why = "same as " + " ".join(kinds)
    out("int " + why)
    return why


def t_floats():
    n = 0
    for lab, v in FLTS:
        why, g = trip([v])
        if why:
            out("flt %s %s" % (lab, why))
        elif same(v, g[0]):
            n += 1
        else:
            try:
                out("flt %s d%.1e" % (lab, g[0] - v))      #@float-ok
            except BaseException as e:
                out("flt %s %s" % (lab, err(e)))
    out("flt ok %d of %d" % (n, len(FLTS)))
    return "%d/%d" % (n, len(FLTS))


def t_maxint():
    # the largest exact odd integer. Beyond the digits that are kept, no odd
    # integer is exact, with decimal or with binary digits.
    lo = 0
    hi = 65
    while hi - lo > 1:
        m = (lo + hi) // 2
        if whole([(1 << m) - 1]):
            hi = m
        else:
            lo = m
    if lo == 0:
        s = "none " + whole([1])
    elif lo == 64:
        s = ">=%d" % ((1 << 64) - 1)
    else:
        lo = (1 << lo) // 2 - 1          # search k in 2 * k + 1
        hi = (1 << hi) // 2 - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            if whole([2 * m + 1]):
                hi = m
            else:
                lo = m
        s = str(2 * lo + 1)
    out("maxint " + s)
    return s


def t_maxlen():
    lo = 0
    hi = LMAX + 1
    why = ""
    m = LMAX
    while hi - lo > 1:
        w = whole(list(range(m - 1)))
        if w:
            hi = m
            why = w
        else:
            lo = m
        m = (lo + hi) // 2
    s = "%d then %s" % (lo, why) if why else ">=%d" % lo
    out("maxlen " + s)
    return lo


def t_time(n):
    a = [MARK] + list(range(n - 1))
    gc.collect()
    t = CLK()
    for i in range(5):
        TS.store_list(LN, a)
    u = CLK()
    for i in range(5):
        TS.recall_list(LN)
    w = CLK()
    u, t = (w - u) * SC * 200.0, (u - t) * SC * 200.0
    s = "ms%d st %.1f rc %.1f" % (n, t, u)                 #@float-ok
    out(s)
    return s


def consent():
    # True if the list may be written
    if not hasattr(TS, "store_list") or not hasattr(TS, "recall_list"):
        out("no TI lists: skipped")
        return False
    try:
        old = list(TS.recall_list(LN))
        if old and old[0] != MARK:
            out("%s is yours: skipped" % LN)
            out("Rename it, then run again.")
            return False
        was = "here, %d items" % len(old)
    except BaseException as e:
        was = "none (%s)" % type(e).__name__[:12]
    page()
    print("C This test WRITES one list:")
    print("  its name is %s" % LN)
    print("  now: " + was)
    print("L1 to L6 are not touched.")
    print("If you have a list %s of" % LN)
    print("your own, press CLEAR.")
    print("ENTER = write, others = skip")
    if _wk() == 105:
        return True
    out("lists skipped")
    return False


def t_lists():
    if not consent():
        SUM.append("C skipped")
        return
    out("C wait: up to 100 writes")
    r = []
    for f in (t_ints, t_floats, t_maxint):
        try:
            r.append(f())
        except BaseException as e:
            r.append(err(e))
            out("C " + r[-1])
    SUM.append("flt %s int %s" % (r[1], r[0]))
    SUM.append("maxint " + r[2])
    top = 0
    try:
        top = t_maxlen()
    except BaseException as e:
        out("maxlen " + err(e))
    s = "len %d no time" % top
    for n in (10, 100, top):
        if n <= top:
            try:
                s = t_time(n)
            except BaseException as e:
                out("ms%d %s" % (n, err(e)))
    SUM.append(s)
    try:
        TS.store_list(LN, [MARK])
        out("%s is now {%d}: you can" % (LN, MARK))
        out("delete it.")
    except BaseException as e:
        out("%s left as it is %s" % (LN, err(e)))


def t_heap():
    f = free()
    out("start %d gc %d" % (F0, f))
    try:
        out("heap %d" % (f + gc.mem_alloc()))
    except BaseException as e:
        out("heap " + err(e))
    b = big()
    out("big %d" % b)
    SUM.append("B %d %d %d" % (F0, f, b))
    # the threshold: ui.engine uses it; the hash: 46532 two bytes, 196 one
    s = "thr %s hash %d" % ("Y" if hasattr(gc, "threshold") else "N",
                            hash("a") % 1000000)
    out(s)


def step(lab, f):
    try:
        f()
    except BaseException as e:
        out("%s %s" % (lab, err(e)))
        SUM.append("%s %s" % (lab, err(e)))


out("PROBE8 v2")
step("B", t_heap)
page()
step("A", t_import)
for _p in PACKS + BASE:
    try:
        evict(_p[0])
    except BaseException:
        pass
page()
step("C", t_lists)
page()
out("PROBE8 SUMMARY")
for _p in SUM:
    print(_p[:W])
print("== PROBE8 end, p%d ==" % (_n[1] + 1))
