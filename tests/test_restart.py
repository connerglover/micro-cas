"""The soft restart (docs/notes/FASTBOOT.md, "The soft restart"): a command that is out of memory
after its retry runs once more in a freshly loaded engine, and the session text is never lost.

The desktop never restarts (gc.mem_free is missing there); these tests inject it."""
import gc
import json
import subprocess
import sys
from pathlib import Path

import pytest

import keyscript as KS
from test_release import load_release_module

ROOT = Path(__file__).resolve().parents[1]
SETUP = '2=>a{enter}f(x)=a*x+1{enter}7{enter}'
OOM = 'Out of memory: restart CAS'


def engine():
    """The session's run module (CVRUN in the --bundled tier), or None."""
    return sys.modules.get('CVRUN') or sys.modules.get('run')


class Heap(object):
    """A gc.mem_free that raises MemoryError in the first `bad` engines once armed (a loaded family
    makes run read it), and counts the engines it met."""

    def __init__(self, bad, armed=lambda run: True):
        self.bad, self.armed, self.engines = bad, armed, []

    def __call__(self):
        run = engine()
        if run is None or not hasattr(run, 'go'):
            return 1 << 20
        if run not in self.engines:
            self.engines.append(run)
        if run.INGO and run.LINE.startswith('diff') and self.armed(run) and \
                len(self.engines) <= self.bad:
            raise MemoryError('injected')
        return 1 << 20


def session(monkeypatch, heap, script):
    if heap is not None:
        monkeypatch.setattr(gc, 'mem_free', heap, raising=False)
    return KS.run(script)


def loading(s, text='Restarting engine...'):
    return sum(1 for c in s.calls if c[0] == 'draw_text' and c[3] == text)


def test_a_command_out_of_memory_is_run_again_in_a_fresh_engine(monkeypatch):
    heap = Heap(1)
    s = session(monkeypatch, heap, SETUP + 'diff(x^3,x){enter}{snap:done}f(3)+ans(){enter}')
    run = s.mods['run']
    assert len(heap.engines) == 2 and run is heap.engines[1] and loading(s) == 1
    assert [e[0] for e in run.HIST] == ['2=>a', 'f(x)=a*x+1', '7', 'diff(x^3,x)', 'f(3)+ans()']
    assert run.HIST[3][1] == '3*x^2' and run.ANS == '3*x^2+7'
    assert run.VARS == {'a': '2'} and run.FUNCS == {'f': (('x',), 'a*x+1')}
    assert OOM not in s.snap('done') and 'Restarted' in s.snap('done')
    u = s.mods['ui']
    assert u.R is run and u.SAVED is None and s.mods['draw'].P is s.mods['parse']
    assert s.mods['parse'].SESS is run and run.BUSY == u.busy and s.globals['R'] is run


def test_exactly_one_restart_per_command_then_the_message(monkeypatch):
    heap = Heap(99)
    s = session(monkeypatch, heap, SETUP + 'diff(x^3,x){enter}{snap:one}8{enter}{snap:ok}'
                                           'diff(x^4,x){enter}{snap:two}')
    assert loading(s) == 2 and len(heap.engines) == 3
    assert OOM in s.snap('one') and OOM in s.snap('two') and OOM not in s.snap('ok').splitlines()[0]
    assert [e[1] for e in s.mods['run'].HIST] == ['2', 'f(x) defined', '7', OOM, '8', OOM]
    assert s.ans == '8'


def test_the_desktop_never_restarts(monkeypatch):
    import ti_system as TS
    state = []

    def escape():
        if engine().LINE.startswith('expand'):
            state.append(1)
            raise MemoryError('injected')
        return False
    monkeypatch.setattr(TS, 'escape', escape)
    s = KS.run('expand((x+y)^20){enter}{snap:low}')
    assert s.mods['run'].MEMFREE is None
    assert state and OOM in s.snap('low') and loading(s) == 0


def test_the_angle_mode_survives(monkeypatch):
    s = session(monkeypatch, Heap(1), '{mode}{enter}{clear}diff(x^2,x){enter}sin(90){enter}')
    assert s.mods['run'].SET == {'deg': 1} and s.ans == '1' and loading(s) == 1


def test_a_steps_job_restarts_without_touching_the_history(monkeypatch):
    for bad, text in ((1, 'Steps'), (2, 'Steps need too much memory')):
        heap = Heap(bad, lambda run: '?' in run.CMDS)      # only while a steps job runs
        with monkeypatch.context() as mp:
            s = session(mp, heap, 'diff(x^2*sin(x),x){enter}{enter}{snap:steps}{clear}2+3{enter}')
        assert loading(s) == 1 and text in s.snap('steps')
        assert [e[1] for e in s.mods['run'].HIST][0] == 'x^2*cos(x)+2*x*sin(x)'
        assert s.ans == '5'


def test_cancel_and_on_work_in_the_rerun(monkeypatch):
    import ti_system as TS
    for key, exc in (('CLEAR', None), ('ON', KeyboardInterrupt)):
        heap = Heap(1)
        real = TS.escape
        hit = []

        def escape():
            run = engine()
            if len(heap.engines) == 2 and run is heap.engines[1] and run.INGO and not hit:
                hit.append(1)
                if exc is not None:
                    raise exc()
                return True
            return real()
        with monkeypatch.context() as mp:
            mp.setattr(TS, 'escape', escape)
            s = session(mp, heap, SETUP + 'diff((x+1)^9*sin(x)*e^x,x)+expand((x+y)^20){enter}'
                                          '{snap:stop}{clear}f(1){enter}')
        assert hit and 'Interrupted' in s.snap('stop') and s.ans == '3', key
        assert loading(s) == 1


@pytest.mark.parametrize('at', (1, 2, 3, 4))
def test_a_restarted_form_job_goes_on_from_the_form_on_the_screen(monkeypatch, at):
    """An Out of memory puts the entry back to its exact form; the rerun must not start there."""
    import ti_system as TS
    real = TS.wait_key
    f5 = KS.KEY['f5']

    def rows(script, fail):
        pressed, first = [], []

        def wait():
            k = real()
            if k == f5:
                pressed.append(k)
            return k

        def mem_free():
            run = engine()
            if fail and run is not None and getattr(run, 'INGO', False) and len(pressed) == at:
                first.append(run)
                if run is first[0]:
                    raise MemoryError('injected')
            return 1 << 20
        with monkeypatch.context() as mp:
            mp.setattr(TS, 'wait_key', wait)
            s = session(mp, mem_free, script)
        assert loading(s) == fail
        return [(e[1], e[5]) for e in s.mods['run'].HIST], s.ans
    for presses in range(at, 6):                # the failing key, and the cycle after it
        script = 'x^2+2x+1+1/(x+1){enter}' + presses * '{f5}'
        assert rows(script, 1) == rows(script, 0), presses


def test_a_form_that_never_fits_starts_the_cycle_again(monkeypatch):
    heap = []

    def mem_free():
        run = engine()
        if heap and run is not None and getattr(run, 'INGO', False):
            raise MemoryError('injected')
        return 1 << 20
    import ti_system as TS
    real = TS.wait_key
    count = [0]

    def wait():
        k = real()
        count[0] += k == KS.KEY['f5']
        heap[:] = [1] if count[0] == 2 else []
        return k
    monkeypatch.setattr(TS, 'wait_key', wait)
    s = session(monkeypatch, mem_free, 'x^2+2x+1+1/(x+1){enter}{f5}{f5}{snap:low}')
    e = s.mods['run'].HIST[0]
    assert OOM in s.snap('low') and loading(s) == 1
    assert e[5] == [('exact', e[1])] and s.ans == e[1]


def test_the_allocation_limit_is_off_while_a_command_computes_and_on_in_its_retry(monkeypatch):
    """gc.threshold collects after every 16 KB: wasted on the floats of a limit, but the retry of
    a command that did not fit needs it (docs/notes/FASTBOOT.md, "Garbage between nodes")."""
    import ti_system as TS
    log = []

    def escape():
        if engine().LINE.startswith('expand'):
            log.append('poll')
            if log.count('poll') == 1:
                raise MemoryError('injected')
        return False
    monkeypatch.setattr(TS, 'escape', escape)
    monkeypatch.setattr(gc, 'threshold', log.append, raising=False)
    s = session(monkeypatch, Heap(0), 'solve(x^2-1,x){enter}expand((x+y)^20){enter}')
    assert loading(s) == 0 and [e[2] for e in s.mods['run'].HIST] == ['ans', 'ans']
    log = [x for k, x in enumerate(log) if x == 'poll' or k == 0 or x != log[k - 1]]
    i = log.index('poll')
    assert log[0] == 16384 and log[1] == -1         # the engine; then typing or the first loop
    assert log[i - 2:i] == [16384, -1]              # on between commands, off in the next loop
    assert -1 not in log[i:] and 16384 in log[i:log.index('poll', i + 1)]


def test_the_entry_loop_repeats_inside_its_try():
    """[on] is raised at a jump. One between the end of the try and the next round ended CAS."""
    import ast
    tree = ast.parse((ROOT / 'src/casevo.py').read_text('ascii'))
    loop = [n for n in tree.body if isinstance(n, ast.While)][0]
    assert isinstance(loop.body[0], ast.Try)
    inner = loop.body[0].body
    assert len(inner) == 1 and isinstance(inner[0], ast.While)
    assert not any(isinstance(n, ast.Continue) for n in ast.walk(loop))


class Tabs(object):
    """ti_draw.draw_text out of memory at the F-key row (every full redraw, never the plain
    panic screen) while `bad` holds."""

    def __init__(self, monkeypatch, bad):
        import ti_draw as TD
        self.real, self.bad, self.hits = TD.draw_text, bad, 0
        monkeypatch.setattr(TD, 'draw_text', self)

    def __call__(self, x, y, s):
        if s == 'Calc' and self.bad():
            self.hits += 1
            raise MemoryError('injected')
        self.real(x, y, s)


def test_an_answer_that_cannot_be_drawn_is_drawn_by_a_fresh_engine(monkeypatch):
    heap = Heap(0)
    tabs = Tabs(monkeypatch, lambda: engine() in heap.engines[:1] and
                engine().HIST)
    s = session(monkeypatch, heap, 'diff(x^3,x){enter}{snap:done}ans()+1{enter}')
    rows = [e[:2] for e in s.mods['run'].HIST]
    assert tabs.hits == 1 and loading(s) == 1 and OOM not in s.snap('done')
    assert rows == [['diff(x^3,x)', '3*x^2'], ['ans()+1', '3*x^2+1']]      # computed once
    assert 'Alg' in s.snap('done') and 'Restarted' in s.snap('done')


def test_a_key_out_of_memory_gets_one_restart_until_a_key_works(monkeypatch):
    on = []
    tabs = Tabs(monkeypatch, lambda: bool(on))
    monkeypatch.setattr(gc, 'mem_free', lambda: 1 << 20, raising=False)
    import ti_system as TS
    real = TS.wait_key
    count = [0]
    # closing the setup menu redraws the whole shell
    keys = KS.parse('7{enter}') + 4 * KS.parse('{mode}{clear}') + KS.parse('{clear}8{enter}')

    def wait():
        count[0] += 1
        on[:] = [1] if 3 <= count[0] <= 10 else []
        return real()
    monkeypatch.setattr(TS, 'wait_key', wait)
    s = KS.run(keys)
    assert tabs.hits >= 2 and loading(s) == 1
    assert [e[1] for e in s.mods['run'].HIST] == ['7', '8']


# -- a failure at every point of the sequence ------------------------------------------------------

EVERY = r'''
import gc, json, sys
import keyscript as KS
EXC = {'MemoryError': MemoryError, 'KeyboardInterrupt': KeyboardInterrupt}[sys.argv[1]]
MODULES = ('node', 'alg', 'parse', 'printer', 'run')
ENGINES = []
def mem_free():
    run = sys.modules.get('run')
    if run is None or not hasattr(run, 'go'):
        return 1 << 20
    run.EVDICT = 1                              # clear the modules, as on the calculator
    if run.INGO and run.LINE.startswith('expand') and not OUT:
        ENGINES[:] = [1]
        OUT.append(1)
    if run.INGO and run.LINE.startswith('expand') and not STARTED:
        raise MemoryError('injected')
    return 1 << 20
gc.mem_free = mem_free
OUT, STARTED, SEEN, POINT = [], [], [], [0]
def lines(frame, event, arg):
    if event == 'line' and STARTED and not FIRED:
        at = (frame.f_code.co_name, frame.f_lineno)
        n = COUNT[at] = COUNT.get(at, 0) + 1
        if n <= 2:                              # each line, the first and second time
            POINT[0] += 1
            if POINT[0] == TARGET:
                FIRED.append('%s:%d' % at)
                raise EXC('injected')
    return lines
def calls(frame, event, arg):
    name, mod = frame.f_code.co_name, frame.f_globals.get('__name__')
    if mod == 'ui' and name == 'drop':
        STARTED.append(1)
    if STARTED and not DONE:
        if mod == 'run' and name == 'go':
            DONE.append(1)
            return None
        if mod in ('ui', 'run', 'draw') and name != '<module>' or name == '<module>' and \
                mod in MODULES and frame.f_lineno <= 1:
            return lines if name != '<module>' else body
    return None
def body(frame, event, arg):                    # a module body: its first line, and half way
    n = COUNT[frame] = COUNT.get(frame, 0) + 1
    if event == 'line' and STARTED and not FIRED and n in (1, 60):
        POINT[0] += 1
        if POINT[0] == TARGET:
            FIRED.append('%s body' % frame.f_globals['__name__'])
            raise EXC('injected')
    return body
out, TARGET = [], 0
while True:
    TARGET += 1
    OUT, STARTED, DONE, FIRED, COUNT, POINT[0] = [], [], [], [], {}, 0
    script = KS.parse('2=>a{enter}f(x)=a*x+1{enter}7{enter}expand((x+1)*2){enter}{snap:after}')
    sys.settrace(calls)
    try:
        s = KS.run(script + KS.parse('{enter}{snap:again}f(3)+ans(){enter}{2nd,mode}'))
    finally:
        sys.settrace(None)
    if not FIRED:
        break
    r = s.mods['run']
    out.append((FIRED[0], s.ended, [e[:2] for e in r.HIST], r.ANS, r.VARS, sorted(r.FUNCS),
                s.snap('after').splitlines()[0], s.mods['ui'].SAVED is None, len(STARTED)))
print(json.dumps(out))
'''


@pytest.mark.parametrize('exc', ['MemoryError', 'KeyboardInterrupt'])
def test_a_failure_at_any_point_keeps_the_session_and_the_next_enter_works(exc):
    pre = 'import sys\nsys.path[:0] = %r\n' % [str(ROOT / p) for p in
                                               ('tests/support', 'shim', 'src')]
    r = subprocess.run([sys.executable, '-c', pre + EVERY, exc], capture_output=True, text=True,
                       timeout=600)
    assert r.returncode == 0, r.stderr[-3000:]
    rows = json.loads(r.stdout.strip().splitlines()[-1])
    where = [row[0] for row in rows]
    assert len(rows) > 40, where
    for part in ('drop:', 'engine:', 'unload:', 'purge:', 'node body', 'run body'):
        assert any(w.startswith(part) for w in where), (part, where)
    for at, ended, hist, ans, variables, funcs, top, restored, restarts in rows:
        assert ended == 'quit' and restored, (at, ended)
        assert hist[:3] == [['2=>a', '2'], ['f(x)=a*x+1', 'f(x) defined'], ['7', '7']], (at, hist)
        rest = hist[3:]
        if rest[0] == ['expand((x+1)*2)', OOM]:     # failed before the drop: the message row stays
            rest = rest[1:]
        assert rest[0] == ['expand((x+1)*2)', '2*x+2'] and rest[-1][0] == 'f(3)+ans()', (at, hist)
        assert ans == '2*x+9' and variables == {'a': '2'} and funcs == ['f'], (at, ans)


# -- the packs --------------------------------------------------------------------------------------

def fail_first(app, command='integrate'):
    """MemoryError from every need() of the first engine while `command` runs."""
    state = {'engine': None}

    def observe(frame):
        if frame.f_code.co_name != app.final('run', 'need'):
            return
        run = app.module('run')
        if state['engine'] is None:
            state['engine'] = run
        app.total = 0 if run is state['engine'] else None
    app.observer = observe
    return state


def restarting(app, frame):
    """A call of ui.drop (another pack may use its short name too)."""
    return frame.f_code is app.get('ui', 'drop').__code__


def test_the_release_drops_and_reloads_every_engine_pack(release_module):
    app = release_module.Release()
    state = fail_first(app)
    old = {}

    def trace(frame):
        inner(frame)
        if restarting(app, frame):
            old.update(app.modules)
    inner, app.observer = app.observer, trace
    app.run('2=>a{enter}integrate(x^2,x,0,a){enter}{snap:done}{f1}{clear}ans()*3{enter}{2nd,mode}')
    app.observer = None
    assert app.ended == 'quit' and app.get('run', 'ANS') == '8'
    assert OOM not in app.snaps['done'] and [e[1] for e in app.get('run', 'HIST')] == ['2', '8/3', '8']
    kinds = app.meta['kinds']
    core = [n for n in app.loads if kinds[n] == 'core']
    assert sorted(core) == sorted(2 * [n for n in kinds if kinds[n] == 'core'])
    assert app.module('run') is not state['engine']
    for name, module in old.items():
        if kinds[name] != 'ui' and app.modules.get(name) is not module:
            left = [k for k, v in vars(module).items() if v is not None and k[:2] != '__']
            assert not left, (name, left)       # its globals are None: the memory is free
    for name in (n for n in kinds if kinds[n] == 'core'):
        assert old[name] is not app.modules[name]
    app.assert_clean()
    assert app.max_depth <= 8


def test_the_release_loads_the_engine_without_the_view_pack(release_module):
    """The engine's packs go into the emptied heap first (ui.BALLAST explains why)."""
    app = release_module.Release()
    fail_first(app)
    app.run('integrate(x^2,x,0,1){enter}')
    app.observer = None
    view = [n for n in app.meta['kinds'] if app.meta['kinds'][n] == 'view'][0]
    core = [i for i, n in enumerate(app.loads) if app.meta['kinds'][n] == 'core'][2:]
    assert len(core) == 2 and app.loads[core[0]:].index(view) > 2, app.loads


def test_a_failed_reload_in_the_packs_keeps_the_session(release_module):
    app = release_module.Release()
    fail_first(app)
    inner = app.observer

    def observe(frame):
        inner(frame)
        if restarting(app, frame):
            app.fail = {app.meta['owner'][app.device('run')]: MemoryError('engine')}
    app.observer = observe
    app.run('2=>a{enter}integrate(x^2,x,0,a){enter}{snap:low}{enter}{snap:next}{2nd,mode}')
    app.observer = None
    assert OOM in app.snaps['low'] and OOM not in app.snaps['next']
    assert [e[1] for e in app.get('run', 'HIST')] == ['2', '8/3']
    app.assert_clean()


@pytest.fixture(scope='module')
def release_module():
    return load_release_module()
