"""Calculator entry-loop acceptance using the actual key map and graphics shim."""
import pytest
import keyscript as KS
import ti_draw as TD


def test_evaluate_chain_and_negative_key():
    s = KS.run('2+3{enter}*2{enter}')
    assert s.ans == '10'
    s = KS.run('2+3{enter}_2{enter}')
    assert s.ans == '-2'


def test_entry_and_repeat():
    s = KS.run('2+3{enter}{enter}{2nd,enter}')
    assert len(s.hist) == 2
    assert s.mods['ui'].LINE == '2+3'


def test_atomic_ans_delete():
    s = KS.run('2{enter}{2nd,(-)}{del}')
    assert s.mods['ui'].LINE == ''


def test_empty_slot_never_evaluates():
    s = KS.run('diff(,x){enter}')
    # MathPrint (MATHPRINT.md 2.2): the engine-free stage finds the slot, so the engine (and its
    # history) never loads
    assert not s.hist and 'run' not in s.mods
    assert 'empty box' in s.screen


def test_history_fraction_paste_is_parenthesized():
    s = KS.run('2/3{enter}x^{up}{enter}')
    assert s.mods['ui'].LINE == 'x^(2/3)'


def test_test_picker_and_definition():
    s = KS.run('a=3{enter}a+2{enter}')
    assert s.ans == '5' and s.mods['run'].VARS['a'] == '3'


def test_evo_keys_forms_fraction_and_xroot():
    # the TI-84 Evo's < > key switches representations (the answer's forms, as F5); its
    # fraction key types /; 2nd x^n is xRoot
    a, b = KS.run('1{frac}4{enter}{<>}'), KS.run('1{frac}4{enter}{f5}')
    assert a.mods['run'].HIST == b.mods['run'].HIST and a.mods['run'].HIST[0][0] == '1/4'
    assert a.mods['run'].HIST[0][5][-1] == ('decimal', '0.25')
    assert KS.run('{2nd,x^n}3,8{enter}').ans == '2'   # the index box first, as drawn


def test_forms_and_angle_setting():
    s = KS.run('sqrt(2){enter}{f5}{mode}{enter}{clear}')
    assert s.ans.startswith('1.414213562')
    assert s.mods['run'].SET == {'deg': 1}              # no theme setting (v1.0.0)


def test_help_example_paste():
    s = KS.run('diff({2nd,f5}{enter}')
    assert 'diff(x^3,x,2)' in s.mods['ui'].LINE


def test_recover_from_interruption():
    s = KS.run('expand((x+y)^20){enter}{clear@1}2+3{enter}')
    assert s.ans == '5'


def test_quit():
    s = KS.run('{2nd,mode}')
    assert s.ended == 'quit' and not s.hist
    assert 'run' not in s.mods          # quitting never needed the engine


def test_clear_history_while_selected():
    s = KS.run('2{enter}{up}{mode}{down}{enter}{enter}{clear}{enter}')
    assert s.hist == [] and s.mods['ui'].MODE == 0
    assert 'Display error' not in s.screen


def test_action_wrap_limit_preserves_original_input_and_caret():
    original = 'x' * 256
    s = KS.run(original + '{f1}{enter}')
    u = s.mods['ui']
    assert u.LINE == original and u.CUR == len(original)
    assert u.STATUS == 'Input limit: 256 characters'
    assert not s.hist


def test_action_wrap_exact_limit_still_succeeds():
    original = 'x' * 246
    s = KS.run(original + '{f1}{enter}')
    u = s.mods['ui']
    assert u.LINE == 'simplify(' + original + ')'
    assert len(u.LINE) == 256 and u.CUR == 255
    assert u.STATUS == ''


@pytest.mark.parametrize('name', ('sin', 'sqrt', 'abs', 'exp', 'log', 'surd', 'd'))
def test_empty_builtin_or_alias_keeps_editor_and_moves_caret(name):
    original = name + '()'
    s = KS.run(original + '{enter}')
    u = s.mods['ui']
    assert not s.hist and u.LINE == original
    assert u.CUR == len(name) + 1
    assert u.STATUS == 'Fill in the empty box'


def test_ans_without_arguments_remains_valid():
    s = KS.run('2{enter}{2nd,(-)}{enter}')
    assert s.ans == '2' and len(s.hist) == 2


def test_decimal_form_hides_approximation_until_exact_returns():
    s = KS.run('sqrt(2){enter}{snap:exact}{f5}{snap:decimal}{f5}{snap:restored}')
    assert '~ 1.414213562' in s.snap('exact')
    assert 'decimal' in s.snap('decimal') and '~ ' not in s.snap('decimal')
    assert 'exact' in s.snap('restored') and '~ 1.414213562' in s.snap('restored')
    assert 'F4' not in s.snap('exact')                  # the label alone, at the top right


@pytest.mark.parametrize('reason, message', ((0, 'Out of memory: restart CAS'),
    (1, 'Interrupted'), (2, 'Expression too complex'), (3, 'Display error')))
def test_panic_works_without_ui_or_layout_phase(monkeypatch, reason, message):
    s = KS.run('2/3{enter}x+1')
    u, d = s.mods['ui'], s.mods['draw']
    before = (u.LINE, u.CUR, s.ans, tuple(s.hist[0]))
    with monkeypatch.context() as patch:
        for module, names in ((u, ('redraw', 'argpos', 'arghelp', 'wrapped', 'empty_slot', 'tidy',
                                   'emodel', 'edkey', 'picker', 'edins', 'eddel',
                                   'edmove', 'edvert', 'paste', 'empty_map', 'edslot', 'edterm',
                                   'leave', 'put', 'tput', 'bmatch', 'spans', 'keep',
                                   'epaint', 'TMPL', 'PLAIN', 'SECOND', 'ALPHA', 'ARGPH',
                                   'ALIAS', 'kmap', 'tmpl', 'TN')),
                              (d, ('layout', 'glyph', 'tree', 'measure', 'place', 'render',
                                   'TPL', 'TGAP', 'MPREC', 'ARGS', 'MFNT', 'mlayout', 'mflat', 'mcall', 'mname',
                                   'mstop', 'mlex', 'mparse', 'mpush', 'mshut', 'mreduce',
                                   'mbox', 'tleaf', 'mplace', 'mmark', 'mrender'))):
            for name in names:
                patch.delattr(module, name)
        TD.reset()
        u.panic(reason)
    assert (u.LINE, u.CUR, s.ans, tuple(s.hist[0])) == before
    assert message in TD.screen_text() and '2/3' in TD.screen_text()
    assert not d.CACHE and not TD.OVERDRAW
    # Once the entry loop restores the UI phase, the next key works normally.
    u.key(45)
    assert u.LINE == '' and u.STATUS == ''


def test_panic_never_retries_failing_layout(monkeypatch):
    s = KS.run('2/3{enter}')
    u, d = s.mods['ui'], s.mods['draw']

    def failure(*args, **kwargs):
        raise MemoryError('persistent layout failure')

    monkeypatch.setattr(d, 'layout', failure)
    u.panic(0)
    assert 'Out of memory: restart CAS' in TD.screen_text() and '2/3' in TD.screen_text()
