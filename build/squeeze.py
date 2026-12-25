"""Make a compiled pack smaller without changing what it does (docs/notes/PACKAGING.md).

MicroPython 1.12 gives every local variable of a function a slot of its own, in order of first
mention. Slots 0 to 15 are read and written with one byte, the others with two, and a call takes
heap for every slot. ``squeeze`` rewrites the MPY v5 bytecode of mpy-cross:

- locals that are never needed at the same time share a slot, the most used ones below 16;
- a jump to a jump goes straight to the end; a jump to a return becomes the return;
- where two paths of a function end in the same instructions, one copy is kept;
- instructions that nothing reaches go.

The result uses only instructions mpy-cross itself writes. A function with ``finally``, ``with``
or a closure is left as it is. ``check`` then follows the old and the new code side by side along
every path, and the build stops if they could ever do something different.
"""
QSTR, UINT, JUMPS = 1, 2, 3
WINDOW = 32                 # QSTR_WINDOW_SIZE of the pinned compiler
CACHED = (0x11, 0x12, 0x13, 0x18)       # LOAD_NAME, LOAD_GLOBAL, LOAD_ATTR, STORE_ATTR: a cache byte
LOAD_N, STORE_N, DELETE_N = 0x24, 0x26, 0x28
LOAD_1, STORE_1 = 0xb0, 0xc0
JUMP, SETUP_EXCEPT = 0x42, 0x48
UNSIGNED = (0x47, 0x48, 0x49, 0x4a, 0x4b)       # SETUP_*, POP_EXCEPT_JUMP, FOR_ITER: forward only
NONE, RETURN = 0x51, 0x63
LEAVES = (JUMP, 0x4a, RETURN, 0x64, 0x65, 0x66)     # and POP_EXCEPT_JUMP, RAISE_*: never fall through
# closures (cells), UNWIND_JUMP, SETUP_WITH, SETUP_FINALLY, WITH_CLEANUP
KEEP = (0x20, 0x21, 0x25, 0x27, 0x29, 0x40, 0x47, 0x49, 0x5c)


def fmt(op):
    return (0x000003a4 >> (2 * (op >> 4))) & 3


def uint(n):
    out = [n & 127]
    while n > 127:
        n >>= 7
        out.append(n & 127 | 128)
    return bytes(reversed(out))


class Reader(object):
    def __init__(self, data, at):
        self.d, self.p, self.win = data, at, []

    def take(self, n):
        self.p += n
        return self.d[self.p - n:self.p]

    def uint(self):
        n = 0
        while True:
            b = self.take(1)[0]
            n = n << 7 | b & 127
            if b < 128:
                return n

    def qstr(self):
        n = self.uint()
        if n == 0:
            return self.take(1)[0]              # a static qstr: its number
        if n & 1:
            q = self.win.pop(-1 - (n >> 1))
        else:
            q = self.take(n >> 1)
        self.win.append(q)
        del self.win[:-WINDOW]
        return q


class Writer(object):
    def __init__(self):
        self.out, self.win = bytearray(), []

    def qstr(self, q):
        if isinstance(q, int):
            self.out += bytes((0, q))
            return
        if q in self.win:
            i = len(self.win) - 1 - self.win.index(q)
            self.out += uint(i << 1 | 1)
            self.win.remove(q)
        else:
            self.out += uint(len(q) << 1) + q
        self.win.append(q)
        del self.win[:-WINDOW]


class Function(object):
    """One raw code: its prelude, code as [op, argument, tail] (a jump's argument is the index
    of the instruction it goes to; the tail is a cache byte or an extra operand), constants and inner functions."""

    def __init__(self, r):
        kind = r.uint()
        if kind & 3:
            raise ValueError('not bytecode')
        size = kind >> 2
        start = r.p
        z = r.take(1)[0]
        S, E, F, A, K, D, n = z >> 3 & 15, z >> 2 & 1, 0, z & 3, 0, 0, 0
        while z & 128:
            z = r.take(1)[0]
            S |= (z & 0x30) << 2 * n
            E |= (z & 2) << n
            F |= (z >> 6 & 1) << n
            A |= (z & 4) << n
            K |= (z >> 3 & 1) << n
            D |= (z & 1) << n
            n += 1
        self.sig = [S + 1, E, F, A, K, D]
        info = cells = n = 0
        while True:
            z = r.take(1)[0]
            cells |= (z & 1) << n
            info |= (z >> 1 & 63) << 6 * n
            n += 1
            if z < 128:
                break
        size -= r.p - start + info + cells
        self.names = (r.qstr(), r.qstr())
        self.lines, self.cells = r.take(info - 4), r.take(cells)
        self.code, at, pos = [], {}, 0
        while pos < size:
            at[pos] = len(self.code)
            op = r.take(1)[0]
            f, arg, pos = fmt(op), None, pos + 1
            extra = op in CACHED or op & 0x9e == 0
            if f == QSTR:
                arg, pos = r.qstr(), pos + 2
            elif f == UINT:
                p = r.p
                arg = r.uint()
                arg = r.d[p:r.p]                # as written: some are signed
                pos += len(arg)
            elif f == JUMPS:
                lo, hi = r.take(2)
                pos += 2
                arg = pos + (lo | hi << 8) - (0 if op in UNSIGNED else 0x8000)
            pos += extra
            self.code.append([op, arg, r.take(extra)])
        if pos != size:
            raise ValueError('bad code size')
        for i in self.code:
            if fmt(i[0]) == JUMPS:
                i[1] = at[i[1]]
        consts, inner = r.uint(), r.uint()
        self.args = [r.qstr() for _ in range(A + K)]
        self.consts = []
        for _ in range(consts):
            p = r.p
            if r.take(1) != b'e':
                r.take(r.uint())
            self.consts.append(r.d[p:r.p])
        self.inner = [Function(r) for _ in range(inner)]

    def write(self, w):
        S, E, F, A, K, D = self.sig
        S -= 1
        head = [(S & 15) << 3 | (E & 1) << 2 | A & 3]
        S, E, A = S >> 4, E >> 1, A >> 2
        while S | E | F | A | K | D:
            head[-1] |= 128
            head.append((F & 1) << 6 | (S & 3) << 4 | (K & 1) << 3 | (A & 1) << 2 | (E & 1) << 1 | D & 1)
            S, E, F, A, K, D = S >> 2, E >> 1, F >> 1, A >> 1, K >> 1, D >> 1
        n, c = len(self.lines) + 4, len(self.cells)
        while True:
            z = (n & 63) << 1 | c & 1
            n, c = n >> 6, c >> 1
            head.append(z | (128 if n | c else 0))
            if not n | c:
                break
        pos, at = 0, []
        for op, arg, tail in self.code:
            at.append(pos)
            f = fmt(op)
            pos += (1 if f == 0 else 1 + len(arg) if f == UINT else 3) + len(tail)
        w.out += uint(len(head) + 4 + len(self.lines) + len(self.cells) + pos << 2) + bytes(head)
        w.qstr(self.names[0])
        w.qstr(self.names[1])
        w.out += self.lines + self.cells
        for i, (op, arg, tail) in enumerate(self.code):
            w.out.append(op)
            f = fmt(op)
            if f == QSTR:
                w.qstr(arg)
            elif f == UINT:
                w.out += arg
            elif f == JUMPS:
                d = at[arg] - at[i] - 3 + (0 if op in UNSIGNED else 0x8000)
                if not 0 <= d < 0x10000:
                    raise ValueError('jump out of range')
                w.out += bytes((d & 255, d >> 8))
            w.out += tail
        w.out += uint(len(self.consts)) + uint(len(self.inner))
        for q in self.args:
            w.qstr(q)
        w.out += b''.join(self.consts)
        for g in self.inner:
            g.write(w)

    # -- the rewrites -----------------------------------------------------------------------

    def next(self, i):
        """The instructions that can run after instruction i (exceptions: see handlers)."""
        op, arg, _ = self.code[i]
        out = [] if op in LEAVES and fmt(op) != JUMPS else [arg] if op in LEAVES else [i + 1]
        if fmt(op) == JUMPS and op not in LEAVES:
            out.append(arg)
        return out

    def jumps(self):
        code = self.code
        for i in code:
            seen = set()
            while fmt(i[0]) == JUMPS and i[0] not in UNSIGNED and code[i[1]][0] == JUMP and i[1] not in seen:
                seen.add(i[1])
                i[1] = code[i[1]][1]
            if i[0] == JUMP and code[i[1]][0] == RETURN:
                i[:] = [RETURN, None, b'']
        live, todo = set(), [0]
        while todo:
            i = todo.pop()
            if i not in live:
                live.add(i)
                todo.extend(self.next(i))
        new = {}
        for i in range(len(code)):
            if i in live:
                new[i] = len(new)
        self.code = [[op, new[arg] if fmt(op) == JUMPS else arg, tail]
                     for i, (op, arg, tail) in enumerate(code) if i in live]

    def tails(self):
        """Replace the earlier of two equal endings by a jump into the later one, the longest
        first. Only forward: a for loop's exit cannot jump back."""
        while True:
            code = self.code
            tries = [(i, x[1]) for i, x in enumerate(code) if x[0] == SETUP_EXCEPT]
            inside = [[t for t in tries if t[0] < i < t[1]] for i in range(len(code))]
            handlers = set(t[1] for t in tries)
            size = [(1 if f == 0 else 1 + len(arg) if f == UINT else 3) + len(tail)
                    for op, arg, tail in code for f in (fmt(op),)]
            ends = {}               # where a path goes on -> the indexes after its last instruction
            for i, (op, arg, _) in enumerate(code):
                if op == JUMP:
                    ends.setdefault(arg, []).append(i)
                elif op in LEAVES:
                    ends.setdefault((op, arg), []).append(i + 1)
            for to in ends:
                if isinstance(to, int) and to and code[to - 1][0] not in LEAVES:
                    ends[to].append(to)             # falls into the place the others jump to
            best = (0,)
            for to, places in ends.items():
                places.sort()
                for y, b in enumerate(places):
                    for a in places[:y]:
                        n = saved = 0
                        while n < a and a <= b - n - 1 and code[a - n - 1] == code[b - n - 1] and \
                                inside[a - n - 1] == inside[b - n - 1] and \
                                (not n or code[a - n - 1][0] not in LEAVES):
                            n += 1
                            saved += size[a - n]
                            if a - n in handlers:
                                saved = 0
                                break
                        if isinstance(to, int) is False:
                            saved -= 3              # the jump; the other kind has one already
                        if saved > best[0]:
                            best = (saved, a, b, n, isinstance(to, int))
            if not best[0]:
                return
            _, a, b, n, jump = best
            goto = dict((a - k, b - k) for k in range(1, n + 1))
            for i in code:
                if fmt(i[0]) == JUMPS:
                    i[1] = goto.get(i[1], i[1])
            code[a - n] = [JUMP, b - n, b'']        # the rest of the copy is unreachable now
            self.jumps()

    def locals(self):
        """[(slot, 'load' | 'store' | 'delete') or None] for every instruction."""
        out = []
        for op, arg, _ in self.code:
            if op in (LOAD_N, STORE_N, DELETE_N):
                n = 0
                for b in arg:
                    n = n << 7 | b & 127
                out.append((n, {LOAD_N: 'load', STORE_N: 'store', DELETE_N: 'delete'}[op]))
            elif LOAD_1 <= op < STORE_1:
                out.append((op - LOAD_1, 'load'))
            elif STORE_1 <= op < STORE_1 + 16:
                out.append((op - STORE_1, 'store'))
            else:
                out.append(None)
        return out

    def slots(self):
        code, use = self.code, self.locals()
        S, E, F, A, K, D = self.sig
        params = A + K + (F & 1) + (F >> 1 & 1)         # *args and **kw have a slot too
        count = {}
        for u in use:
            if u:
                count[u[0]] = count.get(u[0], 0) + 1
        if not count or any(u and u[1] == 'delete' for u in use):
            return
        # what may be needed after each instruction, backwards until nothing changes. Any
        # instruction of a try block may go on in its handler; the block lies between the two
        after = [self.next(i) for i in range(len(code))]
        for i, (op, arg, _) in enumerate(code):
            if op == SETUP_EXCEPT:
                for j in range(i, arg):
                    after[j].append(arg)
        need = [frozenset()] * (len(code) + 1)
        change = True
        while change:
            change = False
            for i in range(len(code) - 1, -1, -1):
                s = frozenset().union(*[need[j] for j in after[i]])
                if use[i]:
                    s = s | {use[i][0]} if use[i][1] == 'load' else s - {use[i][0]}
                if s != need[i]:
                    need[i], change = s, True
        # two locals clash if one is written while the other is still needed
        clash = dict((v, set()) for v in set(count) | set(range(params)))
        first = need[0] | set(range(params))
        for v in first:
            clash[v] |= first
        for i, u in enumerate(use):
            if u and u[1] == 'store':
                for v in frozenset().union(*[need[j] for j in after[i]]):
                    clash[v].add(u[0])
                    clash[u[0]].add(v)
        slot = dict((v, v) for v in range(params))      # the caller fills these
        for v in sorted(count, key=lambda v: (-count[v], v)):
            if v not in slot:
                taken = set(slot[x] for x in clash[v] if x in slot)
                slot[v] = min(set(range(len(taken) + 1)) - taken)
        old, new = max(count) + 1, max(slot.values()) + 1
        self.sig[0] = S - max(old, params) + new
        for i, u in enumerate(use):
            if u:
                n, load = slot[u[0]], u[1] == 'load'
                code[i] = [(LOAD_1 if load else STORE_1) + n, None, b''] if n < 16 else \
                    [LOAD_N if load else STORE_N, uint(n), b'']

    def squeeze(self):
        for g in self.inner:
            g.squeeze()
        if self.cells or any(op in KEEP for op, _, _ in self.code):
            return
        self.jumps()
        self.tails()
        self.slots()


def check(f, g):
    """Raise ValueError unless g does what f does. Both run in step, jumps aside; a slot of g must
    hold the very local that f reads there. A state maps each slot of g to the locals of f whose
    value it has; where paths meet, only what holds on all of them counts."""
    def bad(why):
        raise ValueError('squeeze changed %s: %s' % (f.names[0], why))
    if (f.names, f.args, f.consts, f.cells, f.lines, f.sig[1:]) != \
            (g.names, g.args, g.consts, g.cells, g.lines, g.sig[1:]) or len(f.inner) != len(g.inner):
        bad('its header')
    for a, b in zip(f.inner, g.inner):
        check(a, b)
    if f.sig == g.sig and f.code == g.code:
        return
    uf, ug = f.locals(), g.locals()
    S, E, F, A, K, D = f.sig
    params = A + K + (F & 1) + (F >> 1 & 1)
    top = lambda use: max([params] + [u[0] + 1 for u in use if u])
    if S - top(uf) > g.sig[0] - top(ug):
        bad('less stack')
    unset = frozenset(range(params, top(uf)))           # locals not written yet: all alike
    seen, todo = {}, []

    def go(i, j, tries, state):
        n = 0
        while f.code[i][0] == JUMP and n < len(f.code):
            i, n = f.code[i][1], n + 1
        while g.code[j][0] == JUMP and n < 2 * len(f.code):
            j, n = g.code[j][1], n + 1
        key, old = (i, j, tries), seen.get((i, j, tries))
        if old is not None:
            state = tuple(a & b for a, b in zip(old, state))
        if state != old:
            seen[key] = state
            todo.append(key)

    go(0, 0, (), tuple(frozenset([n]) if n < params else unset for n in range(top(ug))))
    while todo:
        i, j, tries = key = todo.pop()
        state = seen[key]
        (op, arg, tail), (op2, arg2, tail2), u, v = f.code[i], g.code[j], uf[i], ug[j]
        for n in range(len(tries) - 1, -1, -1):         # an exception here goes to this handler
            hi, hj = tries[n]
            if (hi > i) != (hj > j):
                bad('a handler')
            if hi > i:
                go(hi, hj, tries[:n + 1], state)
                break
        if u or v:
            if not u or not v or u[1] != v[1]:
                bad('a local')
            if u[1] == 'store':
                state = tuple(frozenset([u[0]]) if n == v[0] else x - {u[0]} for n, x in enumerate(state))
            elif u[0] not in state[v[0]]:
                bad('local %d read from slot %d' % (u[0], v[0]))
        elif (op, tail) != (op2, tail2) or fmt(op) != JUMPS and arg != arg2:
            bad('an instruction')
        if op == SETUP_EXCEPT:
            tries += ((arg, arg2),)
            if len(tries) > f.sig[1]:
                bad('its try blocks')
        elif op in (0x4a, 0x5d):                        # POP_EXCEPT_JUMP, END_FINALLY
            tries = tries[:-1]
        for a, b in zip(f.next(i), g.next(j)):
            go(a, b, tries, state)


def parse(data):
    r = Reader(data, 4)
    if data[:3] != b'M\x05\x03' or r.uint() != WINDOW:
        raise ValueError('not the MPY v5 of the pinned compiler')
    f = Function(r)
    if r.p != len(data):
        raise ValueError('bytes after the module')
    return f


def write(data, f):
    w = Writer()
    w.out += data[:5]
    f.write(w)
    return bytes(w.out)


def squeeze(data):
    f = parse(data)
    if write(data, f) != data:
        raise ValueError('cannot rewrite this pack byte for byte')
    f.squeeze()
    out = write(data, f)
    check(parse(data), parse(out))
    return out
