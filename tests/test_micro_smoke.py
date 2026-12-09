"""A native harness must prove completion, including runtimes with broken exit codes."""
import importlib.util
import subprocess
from pathlib import Path

import pytest


SPEC = importlib.util.spec_from_file_location(
    'micro_smoke', Path(__file__).resolve().parents[1] / 'build/micro_smoke.py')
MS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MS)


@pytest.mark.parametrize('output', ['', 'Traceback (most recent call last):\nAssertionError\n',
                                    'UI PASS: wrong suite\n'])
def test_zero_exit_without_suite_completion_fails(monkeypatch, tmp_path, output):
    monkeypatch.setattr(MS, 'prepare', lambda *a: tmp_path)
    monkeypatch.setattr(MS.subprocess, 'run', lambda *a, **k:
                        subprocess.CompletedProcess(a[0], 0, output, ''))
    with pytest.raises(SystemExit, match='did not complete'):
        MS.main(['--run', 'micropython', '--suite', 'ui_calculus'])


def test_complete_native_suite(monkeypatch, tmp_path):
    monkeypatch.setattr(MS, 'prepare', lambda *a: tmp_path)
    monkeypatch.setattr(MS.subprocess, 'run', lambda *a, **k:
                        subprocess.CompletedProcess(a[0], 0, 'UI CALCULUS PASS: 7 commands\n', ''))
    MS.main(['--run', 'micropython', '--suite', 'ui_calculus'])


def test_edit_suite_is_generated_and_named(monkeypatch, tmp_path):
    names = {'LINE': 'LINE', 'ED1D': 'ED1D', 'ANS': 'ANS', 'HIST': 'HIST'}
    source = MS.edit_ui(names)
    compile(source, 'ui_edit.py', 'exec')
    assert 'UI EDIT PASS' in source and len(MS.EDIT_LINES) == 3
    monkeypatch.setattr(MS, 'prepare', lambda *a: tmp_path)
    monkeypatch.setattr(MS.subprocess, 'run', lambda *a, **k:
                        subprocess.CompletedProcess(a[0], 0, 'UI EDIT PASS: 3 long\n', ''))
    MS.main(['--run', 'micropython', '--suite', 'ui_edit'])


def test_steps_suite_is_generated_and_named(monkeypatch, tmp_path):
    names = {'R': 'R', 'STEPS': 'STEPS', 'HIST': 'HIST'}
    source = MS.steps_ui(names)
    compile(source, 'ui_steps.py', 'exec')
    assert 'UI STEPS PASS' in source
    assert sum(1 for c in MS.STEPS_CASES if c[2]) == 9 and MS.STEPS_CASES[-1][2] == 0
    monkeypatch.setattr(MS, 'prepare', lambda *a: tmp_path)
    monkeypatch.setattr(MS.subprocess, 'run', lambda *a, **k:
                        subprocess.CompletedProcess(a[0], 0, 'UI STEPS PASS: 10 commands\n', ''))
    MS.main(['--run', 'micropython', '--suite', 'ui_steps'])


def test_steps_session_suite_is_generated_and_named(monkeypatch, tmp_path):
    names = {'R': 'R', 'STEPS': 'STEPS', 'HIST': 'HIST'}
    source = MS.steps_ui(names, MS.SESSION_CASES, 'UI STEPS SESSION')
    compile(source, 'ui_steps_session.py', 'exec')
    assert 'UI STEPS SESSION PASS' in source and 'UI STEPS PASS' not in source
    assert sum(1 for c in MS.SESSION_CASES if c[2]) == 5 and MS.SESSION_CASES[-1][2] == 0
    monkeypatch.setattr(MS, 'prepare', lambda *a: tmp_path)
    monkeypatch.setattr(MS.subprocess, 'run', lambda *a, **k:
                        subprocess.CompletedProcess(a[0], 0, 'UI STEPS SESSION PASS: 6 commands\n', ''))
    MS.main(['--run', 'micropython', '--suite', 'ui_steps_session'])


def test_long_session_suite_is_generated_and_named(monkeypatch, tmp_path):
    source = MS.long_ui({'HIST': 'HIST'})
    compile(source, 'ui_long.py', 'exec')
    assert 'UI LONG PASS' in source and len(MS.LONG_CASES) == 21 and MS.LONG_CASES[-1] == ('2+3', '5')
    monkeypatch.setattr(MS, 'prepare', lambda *a: tmp_path)
    monkeypatch.setattr(MS.subprocess, 'run', lambda *a, **k:
                        subprocess.CompletedProcess(a[0], 0, 'UI LONG PASS: 21 commands' + chr(10), ''))
    MS.main(['--run', 'micropython', '--suite', 'ui_long'])


def test_new_commands_suite_is_generated_and_named(monkeypatch, tmp_path):
    source = MS.long_ui({'HIST': 'HIST'}, MS.NEW_CASES, 'UI NEW')
    compile(source, 'ui_new.py', 'exec')
    assert 'UI NEW PASS' in source and len(MS.NEW_CASES) == 21 and MS.NEW_CASES[-1][:2] == ('2+3', '5')
    monkeypatch.setattr(MS, 'prepare', lambda *a: tmp_path)
    monkeypatch.setattr(MS.subprocess, 'run', lambda *a, **k:
                        subprocess.CompletedProcess(a[0], 0, 'UI NEW PASS: 21 commands' + chr(10), ''))
    MS.main(['--run', 'micropython', '--suite', 'ui_new'])


def test_names_suite_is_generated_and_named(monkeypatch, tmp_path):
    source = MS.names_ui(['CASUI', 'CASMNU'])
    compile(source, 'names.py', 'exec')
    assert 'NAMES PASS' in source and "('CASUI', 'CASMNU')" in source
    monkeypatch.setattr(MS, 'prepare', lambda *a: tmp_path)
    monkeypatch.setattr(MS.subprocess, 'run', lambda *a, **k:
                        subprocess.CompletedProcess(a[0], 0, 'NAMES PASS: 40 names free\n', ''))
    MS.main(['--run', 'micropython', '--suite', 'names'])


def test_restart_suite_is_generated_and_named(monkeypatch, tmp_path):
    source = MS.restart_ui({})
    compile(source, 'ui_restart.py', 'exec')
    assert 'UI RESTART PASS' in source and len(MS.RESTART_CASES) == 7
    monkeypatch.setattr(MS, 'prepare', lambda *a: tmp_path)
    monkeypatch.setattr(MS.subprocess, 'run', lambda *a, **k:
                        subprocess.CompletedProcess(a[0], 0, 'UI RESTART PASS: 21 restarts\n', ''))
    MS.main(['--run', 'micropython', '--suite', 'ui_restart'])


def test_a_soft_restart_fails_every_other_suite():
    """A heap gate that only passes because the engine was reloaded is no pass."""
    shim = {}
    exec(MS.GRAPHICS, shim)
    shim['draw_text'](45, 19, 'Restarting engine...')
    assert shim['ERROR'] == 'Restarting engine...'
    ui = (Path(__file__).resolve().parents[1] / 'src/ui.py').read_text('utf-8')
    assert "'Restarting engine...'" in ui
