# Module-level entry loop: no main wrapper consumes an EVO Python frame. Only the UI loads
# here; U.engine() imports the engine on first use (docs/notes/FASTBOOT.md).
import time
T0 = None           # the boot clock: the same source as ui.clock()
if hasattr(time, 'monotonic'):
    T0 = time.monotonic()
elif hasattr(time, 'ticks_ms'):
    T0 = time.ticks_ms()
import ti_system as TS
import ui as U

R = None            #@lazy run
U.boot(T0)
k = last = n = 0    # n: 1 a job, or a key after one that worked, may get a new engine; 2 now
a = r = None        # the key's job and its record, until the answer is on the screen
while True:
    try:
        while True:             # inside the try: [on] is raised at the jump back
            if n == 2:                  # out of memory after every retry: a heap in one piece
                n = 0
                R = None
                U.drop(a)
                R = U.engine()          # before the UI code loads again: ui.BALLAST
                if a is None:
                    U.panic(0)          # the key is lost, the session is not
            if a is None:
                last = k
                k = TS.wait_key()
                if U.SAVED is not None:
                    R = U.engine()      # the load after a drop was cut short: the history again
                a = U.key(k)
                r = None
                n = 1
                if a is U.QUIT:
                    break
            if a is not None:
                R = U.engine()
                if r is None:
                    r = R.go(a)
                if n and r[1] is R.M_OOM and R.MEMFREE is not None:
                    r = None
                    raise MemoryError()
                R.room('layout')        # on the calculator: make room before the UI code reloads
                U.show(a, r)
                a = None
    except BaseException as e:      # a plain screen with the message; anything else re-raised
        e = U.reason(e)
        if e == 0 and n and U.R is not None and U.R.MEMFREE is not None:
            n = 2
        else:
            U.panic(e)
            a = None
            n = 0
    if a is U.QUIT or last == 21 and k == 22:   # 2nd MODE quits even when the key code cannot load
        break
