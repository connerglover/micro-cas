"""Conservative, line-preserving identifier shrinking for device source bundles.

``make_mapping({module_name: source})`` plans one universal word mapping. ``transform``
applies that mapping to one source without changing line breaks. ``shrink_sources`` returns
``(rewritten_sources, mapping)``. Run this before or after phase-one whitespace minification,
but before replacing source import names with device import names (or use device module keys).

Every replacement is global by identifier spelling, including locals, keyword references,
and project-module attributes. Fresh targets cannot capture an existing local. A spelling
used as an import binding, builtin/native/unknown attribute, keyword argument, class member,
or ambiguous string is reserved everywhere. Computed uppercase reflection reserves uppercase
names. These conservative exclusions are deliberate: a smaller safe map beats a broken app.

Only exact string literals proven to describe reflection or g_* registry entries are
rewritten. Runtime keys, expression templates, comments, and error messages retain their
contents. Existing grammar and physical line count are preserved; inserted identifiers and
string spellings are valid Python 3.4. No AST unparse or runtime wrapper is introduced.
"""
import ast
import builtins
import io
import keyword
import string
import tokenize


REFLECT = {'getattr', 'setattr', 'hasattr', 'delattr'}
ALPHABET = string.ascii_lowercase + string.ascii_uppercase


class ShrinkError(ValueError):
    pass


def _bindings(tree):
    """All bindings in module scope, without descending into functions or classes."""
    out = set()
    pending = list(tree.body)
    while pending:
        node = pending.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(node.name)
            continue
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            out.add(node.id)
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            continue
        pending.extend(ast.iter_child_nodes(node))
    return out


def _native_names():
    out = set(dir(builtins)) | set(keyword.kwlist)
    for value in (str, bytes, int, float, complex, list, tuple, dict, set, object, type,
                  Exception, type(iter([])), type((v for v in ()))):
        out.update(dir(value))
    return out


class Aliases(set):
    """Names that hold a project module in one source. tables: names that hold the MODS table
    itself (M = R.MODS); modules: every project module; exported: the attributes that hold a
    project module in every module that binds them (CASUI.R)."""
    def __init__(self, names=(), modules=(), exported=()):
        set.__init__(self, names)
        self.tables = set()
        self.modules = frozenset(modules)
        self.exported = frozenset(exported)


def _mods_table(node, aliases):
    if isinstance(node, ast.Name):
        return node.id in aliases.tables
    return isinstance(node, ast.Attribute) and node.attr == 'MODS' and _module_value(node.value, aliases)


def _module_value(node, aliases):
    """Recognize project modules, including aliases returned by the lazy loader."""
    if isinstance(node, ast.Name):
        return node.id in aliases
    if isinstance(node, ast.Attribute):
        return node.attr in aliases.exported and _module_value(node.value, aliases)
    if isinstance(node, ast.Subscript):
        return _mods_table(node.value, aliases)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        # __import__('PACK'), how a soft pack is reached
        return node.func.id == '__import__' and len(node.args) == 1 and not node.keywords and \
            isinstance(node.args[0], ast.Constant) and node.args[0].value in aliases.modules
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        value = node.func.value
        if node.func.attr == 'need':
            return _module_value(value, aliases)
        if node.func.attr == 'get':
            return _mods_table(value, aliases)
    return False


def _pair(target, value, stores):
    """Record what each name of an assignment target receives; an unpacked value is unknown."""
    if isinstance(target, ast.Name):
        stores.setdefault(target.id, []).append(value)
    elif isinstance(target, (ast.Tuple, ast.List)):
        same = isinstance(value, (ast.Tuple, ast.List)) and len(value.elts) == len(target.elts) and \
            not any(isinstance(e, ast.Starred) for e in value.elts + target.elts)
        for i, part in enumerate(target.elts):
            _pair(part, value.elts[i] if same else UNKNOWN, stores)
    elif isinstance(target, ast.Starred):
        _pair(target.value, UNKNOWN, stores)


UNKNOWN = ast.Name(id='_unknown_value')


def _aliases(tree, modules, seeds=(), exported=()):
    aliases = Aliases(seeds, modules, exported)
    imports = set()
    stores = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for name in node.names:
                imports.update(name.name.split('.'))
                imports.add(name.asname or name.name.split('.')[0])
                if name.name in modules:
                    aliases.add(name.asname or name.name)
        elif isinstance(node, ast.ImportFrom):
            imports.update((node.module or '').split('.'))
            for name in node.names:
                imports.add(name.name)
                imports.add(name.asname or name.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                _pair(target, node.value, stores)
        elif isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension, ast.AugAssign)):
            _pair(node.target, UNKNOWN, stores)
        elif isinstance(node, ast.withitem) and node.optional_vars is not None:
            _pair(node.optional_vars, UNKNOWN, stores)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            stores.setdefault(node.name, []).append(UNKNOWN)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            # A module alias shadowed by a parameter is no longer proven module-valued.
            args = node.args.posonlyargs + node.args.args + node.args.kwonlyargs
            for arg in args:
                stores.setdefault(arg.arg, []).append(UNKNOWN)
    changed = True
    while changed:
        changed = False
        for name, values in stores.items():
            nonnull = [v for v in values if not isinstance(v, ast.Constant) or v.value is not None]
            if name not in aliases.tables and nonnull and all(_mods_table(v, aliases) for v in nonnull):
                aliases.tables.add(name)
                changed = True
            if name not in aliases and nonnull and all(_module_value(v, aliases) for v in nonnull):
                aliases.add(name)
                changed = True
    # Imported aliases that are ever rebound to a non-module value are ambiguous globally.
    while True:
        ambiguous = {name for name in aliases if name in stores and
                     not all(_module_value(v, aliases) or isinstance(v, ast.Constant) and
                             v.value is None for v in stores[name])}
        if not ambiguous:
            break
        aliases.difference_update(ambiguous)
    return aliases, imports


def _exported(trees, seeds):
    """Attributes that hold a project module in every module binding them at its top level.
    An attribute some module also uses for another value stays unknown."""
    good, bad = set(), set()
    for name, tree in trees.items():
        aliases, _ = _aliases(tree, set(trees), seeds.get(name, ()))
        for node in tree.body:
            if isinstance(node, ast.Import):
                for entry in node.names:
                    if entry.name in trees:
                        good.add(entry.asname or entry.name)
        bound = _bindings(tree)
        good.update(bound & aliases)
        bad.update(bound - aliases)
    return good - bad


def _parents(tree):
    return {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}


def _safe_literal(node, parents, aliases):
    parent = parents.get(node)
    if isinstance(parent, ast.Call) and isinstance(parent.func, ast.Name) and parent.func.id in REFLECT:
        return len(parent.args) > 1 and parent.args[1] is node and _module_value(parent.args[0], aliases)
    if not node.value.startswith('g_'):
        return False
    # Generator registry entries are container values, never command/runtime dictionary keys.
    nested = False
    while isinstance(parent, (ast.Tuple, ast.List, ast.Dict)):
        if isinstance(parent, ast.Dict) and node in parent.keys:
            return False
        nested = True
        node = parent
        parent = parents.get(node)
    return nested and isinstance(parent, (ast.Assign, ast.AnnAssign))


def _literal_is_one_token(source, node):
    segment = ast.get_source_segment(source, node)
    if segment is None:
        return False
    tokens = [t for t in tokenize.generate_tokens(io.StringIO(segment).readline)
              if t.type not in (tokenize.NEWLINE, tokenize.NL, tokenize.ENDMARKER)]
    return len(tokens) == 1 and tokens[0].type == tokenize.STRING


def _registry_reference(node, tree, aliases):
    """The two device dispatch forms: registry tuple[index], and for key,name in TABLE."""
    if isinstance(node, ast.Subscript):
        base = node.value
        while isinstance(base, ast.Subscript):
            base = base.value
        if isinstance(base, ast.Attribute):
            return _module_value(base.value, aliases)
        if isinstance(base, ast.Name):
            for assignment in ast.walk(tree):
                if isinstance(assignment, ast.Assign) and any(
                        isinstance(t, ast.Name) and t.id == base.id for t in assignment.targets):
                    value = assignment.value
                    if isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute):
                        owner = value.func.value
                        if isinstance(owner, ast.Attribute) and _module_value(owner.value, aliases):
                            return True
    if isinstance(node, ast.Name):
        for loop in ast.walk(tree):
            if isinstance(loop, ast.For) and isinstance(loop.target, (ast.Tuple, ast.List)):
                if any(isinstance(t, ast.Name) and t.id == node.id for t in loop.target.elts):
                    if isinstance(loop.iter, ast.Name):
                        for assignment in tree.body:
                            if isinstance(assignment, ast.Assign) and any(
                                    isinstance(t, ast.Name) and t.id == loop.iter.id for t in assignment.targets):
                                return isinstance(assignment.value, (ast.List, ast.Tuple))
    return False


def _short_names():
    # aa, ab, ... aZ, ba, ...; 2+ characters avoid tiny bindings and common Python locals.
    width = 2
    while True:
        digits = [0] * width
        while True:
            yield ''.join(ALPHABET[i] for i in digits)
            j = width - 1
            while j >= 0 and digits[j] == len(ALPHABET) - 1:
                digits[j] = 0
                j -= 1
            if j < 0:
                break
            digits[j] += 1
        width += 1


def _clears_every_name(call, parents):
    """setattr(obj, k, None) inside 'for k in dir(obj)': it reaches every attribute that
    exists at run time, whatever it is called, so it constrains no spelling (run.unload)."""
    if len(call.args) != 3 or call.keywords:
        return False
    obj, key, value = call.args
    if not (isinstance(key, ast.Name) and isinstance(value, ast.Constant) and value.value is None):
        return False
    node = parents.get(call)
    while node is not None:
        if isinstance(node, ast.For) and isinstance(node.target, ast.Name) and \
                node.target.id == key.id and isinstance(node.iter, ast.Call) and \
                isinstance(node.iter.func, ast.Name) and node.iter.func.id == 'dir' and \
                len(node.iter.args) == 1 and ast.dump(node.iter.args[0]) == ast.dump(obj):
            return True
        if isinstance(node, (ast.FunctionDef, ast.Module)):
            return False
        node = parents.get(node)
    return False


def _unsafe_alias(node, parents):
    """A reflecting builtin read as a value: its calls under another name go unseen. Allowed are
    a pack's own binding (getattr = getattr) and a local setattr that only clears every name."""
    parent = parents.get(node)
    if node.id not in REFLECT or not isinstance(node.ctx, ast.Load) or \
            isinstance(parent, ast.Call) and parent.func is node:
        return False
    if not (isinstance(parent, ast.Assign) and len(parent.targets) == 1 and
            isinstance(parent.targets[0], ast.Name)):
        return True
    name = parent.targets[0].id
    if name == node.id:
        return False
    scope = parents.get(parent)
    while not isinstance(scope, (ast.FunctionDef, ast.Module)):
        scope = parents.get(scope)
    if node.id != 'setattr' or isinstance(scope, ast.Module):
        return True
    return any(use.id == name and isinstance(use.ctx, ast.Load) and
               not (isinstance(parents[use], ast.Call) and parents[use].func is use and
                    _clears_every_name(parents[use], parents))
               for use in ast.walk(scope) if isinstance(use, ast.Name))


def make_mapping(sources, reserved=(), local_names=False, seeds=None):
    """Return a stable old-name -> new-name dict; keys in sources are import module names."""
    trees = {name: ast.parse(source, filename=name) for name, source in sources.items()}
    candidates = set()
    for tree in trees.values():
        candidates.update(_bindings(tree))
        if local_names:
            for node in ast.walk(tree):
                if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
                    candidates.add(node.id)
                elif isinstance(node, ast.arg):
                    candidates.add(node.arg)
                elif isinstance(node, ast.ExceptHandler) and node.name:
                    candidates.add(node.name)
    blocked = _native_names() | set(reserved)
    used = set(blocked)
    counts = {}
    computed_upper = False
    # A resident may receive its session module from boot(), e.g. P.SESS=R. Track that
    # attribute into the receiving module, including its initial None placeholder.
    given = seeds or {}
    seeds = {name: set(given.get(name, ())) for name in sources}
    for tree in trees.values():
        aliases, imports = _aliases(tree, set(sources))
        owners = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for entry in node.names:
                    if entry.name in sources:
                        owners[entry.asname or entry.name] = entry.name
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and _module_value(node.value, aliases):
                for target in node.targets:
                    if isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name):
                        owner = owners.get(target.value.id)
                        if owner is not None:
                            seeds[owner].add(target.attr)
    exported = _exported(trees, seeds)
    for name in sorted(sources):
        source, tree = sources[name], trees[name]
        aliases, imports = _aliases(tree, set(sources), seeds[name], exported)
        blocked.update(imports)
        parents = _parents(tree)
        for token in tokenize.generate_tokens(io.StringIO(source).readline):
            if token.type == tokenize.NAME:
                used.add(token.string)
                counts[token.string] = counts.get(token.string, 0) + 1
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and not _module_value(node.value, aliases):
                blocked.add(node.attr)
            elif isinstance(node, ast.keyword) and node.arg:
                blocked.add(node.arg)
            elif isinstance(node, ast.ClassDef):
                blocked.update(_bindings(node))
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                if node.value.isidentifier():
                    used.add(node.value)
                if node.value in candidates and not (_safe_literal(node, parents, aliases) and
                                                       _literal_is_one_token(source, node)):
                    blocked.add(node.value)
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in REFLECT:
                if _clears_every_name(node, parents):
                    continue                # names come from dir() at run time: any spelling
                if len(node.args) > 1 and not isinstance(node.args[1], ast.Constant):
                    lookup = node.args[1]
                    target = lookup.func if isinstance(lookup, ast.Call) else None
                    if isinstance(target, ast.Attribute) and target.attr == 'upper' and _module_value(node.args[0], aliases):
                        computed_upper = True
                    elif not (_module_value(node.args[0], aliases) and _registry_reference(lookup, tree, aliases)):
                        blocked.update(candidates)
            elif isinstance(node, ast.Name) and _unsafe_alias(node, parents):
                blocked.update(candidates)
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ('eval', 'exec', 'globals', 'locals'):
                blocked.update(candidates)
    if computed_upper:
        blocked.update(name for name in candidates if name.isupper())
    eligible = [name for name in candidates if name not in blocked and len(name) > 2 and
                name.isascii() and name.isidentifier() and not name.startswith('__')]
    eligible.sort(key=lambda name: (-(len(name) - 2) * counts.get(name, 0), name))
    mapping = {}
    shorts = _short_names()
    for name in eligible:
        short = next(shorts)
        while short in used:
            short = next(shorts)
        if len(short) < len(name):
            mapping[name] = short
            used.add(short)
    return mapping


def _lexical_names(source):
    """Names sharing lexical namespaces; attributes belong to their receiver."""
    return _lexical_names_of(ast.parse(source))


def _lexical_names_of(tree):
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            names.add(node.id)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.arg):
            names.add(node.arg)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            names.add(node.name)
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            names.update(node.names)
    return names


# Slots of a MicroPython 1.12 dict (py/map.c): it grows to the next size only when it is full.
MAP_SIZES = (0, 2, 4, 6, 8, 10, 12, 17, 23, 29, 37, 47, 59, 73, 97, 127, 167, 223, 293, 389, 521,
             691, 919)


def name_hashes(name):
    """qstr_compute_hash (py/qstr.c) kept in two bytes (the MicroPython default) and in one.
    Which of them the EVO keeps is not known, so spellings are chosen for both."""
    h = 5381
    for c in name.encode('ascii'):
        h = (h * 33 & 0xffffffff) ^ c
    return h & 0xffff or 1, h & 0xff or 1


# MicroPython 1.12's collector (py/gc.c) follows a block's children from a 64-entry stack. It marks
# the others and rescans the whole heap for them, and a block that needs the stack again in that
# pass costs one more pass. So in a table of more slots than that, modules and containers go
# first; what is dropped then is functions, which lead to nothing large.
GCSTACK = 64
EARLY = 48                  # leaves room for what the stack holds already


class Table:
    """The globals table of one module, filled as MicroPython fills it (linear probing), once
    for each hash width."""
    def __init__(self, entries):
        size = next(n for n in MAP_SIZES if n >= entries)
        self.slots = [[None] * size, [None] * size]

    def _find(self, slots, h):
        at = h % len(slots)
        steps = 0
        while slots[at] is not None:
            at = (at + 1) % len(slots)
            steps += 1
        return at, steps

    def steps(self, hashes, early=False):
        """Slots read past the first one to reach a name added now, both widths together. early:
        and ten for each width that puts the name past the slots the collector surely follows."""
        found = [self._find(s, h) for s, h in zip(self.slots, hashes)]
        return sum(steps + (10 if early and at >= EARLY else 0) for at, steps in found)

    def add(self, name):
        for slots, h in zip(self.slots, name_hashes(name)):
            slots[self._find(slots, h)[0]] = name


def _globals(tree):
    """Every name the module's table holds once its body has run."""
    out = _bindings(tree) | {'__name__', '__file__'}
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)) and node in tree.body:
            out.update(entry.asname or entry.name.split('.')[0] for entry in node.names)
        elif isinstance(node, ast.Global):
            out.update(node.names)
    return out


def _containers(tree):
    """Module-level names that may hold a list, dict, tuple or other object with children."""
    out = set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and not isinstance(node.value, (ast.Constant, ast.Name)):
            out.update(n.id for t in node.targets for n in ast.walk(t) if isinstance(n, ast.Name))
    for node in ast.walk(tree):
        if isinstance(node, ast.Global):
            out.update(node.names)
    return out


def _module_imports(tree, modules):
    """{binding: module} of the project modules that a source imports at its top level."""
    return dict((entry.asname or entry.name, entry.name) for node in tree.body
                if isinstance(node, ast.Import) for entry in node.names if entry.name in modules)


def import_aliases(sources, mapping, extra_sources=()):
    """{module: {binding: spelling}}: a spelling with an early slot (EARLY) for each project module
    that a source with a table of more than GCSTACK slots imports. They choose before every other
    name (coalesce_mapping aliases) and are applied by alias_imports after transform; bindings
    that some source reads as an attribute keep their names."""
    trees = dict((name, ast.parse(source)) for name, source in sources.items())
    taken = _native_names()
    attributes = set()
    for tree in list(trees.values()) + [ast.parse(source) for source in extra_sources]:
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute):
                attributes.add(node.attr)
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                attributes.add(node.value)
        taken |= _lexical_names_of(tree)
    out = {}
    for name in sorted(trees):
        found = _module_imports(trees[name], sources)
        bound = _globals(trees[name])
        table = Table(len(bound))
        if len(table.slots[0]) <= GCSTACK:
            continue
        for other in sorted(bound - found.keys() - mapping.keys()):
            table.add(other)
        for binding in sorted(found):
            choices = [a + b for a in ALPHABET for b in ALPHABET
                       if a + b not in taken and a + b not in attributes]
            best = None if binding in attributes - {found[binding]} or not choices else \
                min(choices, key=lambda c: table.steps(name_hashes(c), True))
            if best is not None:
                out.setdefault(name, {})[binding] = best
                taken.add(best)
            table.add(best or binding)
    return out


def alias_imports(source, spellings):
    """Rename the module bindings of one source: import CASK1 becomes import CASK1 as xy."""
    starts = [0]
    for line in source.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    edits = []
    for node in ast.walk(ast.parse(source)):
        begin = starts[node.lineno - 1] + node.col_offset if hasattr(node, 'lineno') else 0
        if isinstance(node, ast.Import):
            text = ast.get_source_segment(source, node)
            names = ['%s as %s' % (e.name, spellings[e.asname or e.name])
                     if (e.asname or e.name) in spellings else
                     e.name + (' as ' + e.asname if e.asname else '') for e in node.names]
            edits.append((begin, begin + len(text), 'import ' + ','.join(names)))
        elif isinstance(node, ast.Name) and node.id in spellings:
            edits.append((begin, begin + len(node.id), spellings[node.id]))
        elif isinstance(node, (ast.arg, ast.ExceptHandler, ast.Global)) and set(spellings) & set(
                node.names if isinstance(node, ast.Global) else
                [node.arg if isinstance(node, ast.arg) else node.name]):
            raise ShrinkError('a module binding is shadowed or assigned')
    for begin, end, text in sorted(edits, reverse=True):
        source = source[:begin] + text + source[end:]
    return source


def coalesce_mapping(sources, mapping, extra_sources=(), reserved=(), spread=False,
                     aliases=None):
    """Reuse fresh spellings only for names that never share a module's scopes.

    spread: choose the spelling of each module-level name so that its hash meets a free slot of
    the globals table (Table). MicroPython finds a global by probing from its hash on, and these
    tables are up to 97% full: with spellings given out in order a lookup in the engine pack read
    11 to 26 slots on average, and any edit moved that figure. The most used names choose first,
    but in a table past GCSTACK slots the containers do. aliases: import_aliases.

    MicroPython retains interned identifier strings even after code eviction.
    Coloring this conservative interference graph bounds that permanent pool.
    Attribute accesses and proven reflection still use the universal word map;
    every target namespace's own lexical bindings keep distinct spellings.
    Extra entry/probe sources participate in capture prevention too.
    """
    conflicts = {name: set() for name in mapping}
    extra_sources = tuple(extra_sources)
    unavailable = _native_names() | set(reserved)
    written = set()
    for source in list(sources.values()) + list(extra_sources):
        for token in tokenize.generate_tokens(io.StringIO(source).readline):
            if token.type == tokenize.NAME:
                unavailable.add(token.string)
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.isidentifier():
                unavailable.add(node.value)
            elif isinstance(node, ast.Attribute) and isinstance(node.ctx, (ast.Store, ast.Del)):
                written.add(node.attr)
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in REFLECT:
                if len(node.args) > 1 and isinstance(node.args[1], ast.Constant):
                    written.add(node.args[1].value)
        names = _lexical_names(source) & mapping.keys()
        for name in names:
            conflicts[name].update(names - {name})
    # Writes can introduce a receiver binding absent from its own source. Keep
    # these spellings unique without assuming that every module alias is static.
    for name in written & mapping.keys():
        conflicts[name].update(mapping.keys() - {name})
        for other in mapping.keys() - {name}:
            conflicts[other].add(name)
    targets = []
    fresh = _short_names()
    result = {}
    if spread:
        tables, homes, counts, early = {}, {}, {}, set()
        for module in sorted(sources):
            tree = ast.parse(sources[module])
            renamed = (aliases or {}).get(module, {})
            bound = _globals(tree) - renamed.keys() | set(renamed.values())
            unavailable.update(renamed.values())
            tables[module] = Table(len(bound))
            if len(tables[module].slots[0]) > GCSTACK:
                early |= _containers(tree) & bound
            for name in sorted(bound - mapping.keys()):
                tables[module].add(name)
            for name in bound & mapping.keys():
                homes.setdefault(name, []).append(module)
            for token in tokenize.generate_tokens(io.StringIO(sources[module]).readline):
                if token.type == tokenize.NAME:
                    counts[token.string] = counts.get(token.string, 0) + 1
        choices = [a + b for a in ALPHABET for b in ALPHABET if a + b not in unavailable]
        hashes = dict((c, name_hashes(c)) for c in choices)
        held = set()
        for name in sorted(homes, key=lambda name: (name not in early, -counts.get(name, 0), name)):
            used = {result[other] for other in conflicts[name] if other in result}
            best = None
            for at, c in enumerate(choices):
                if c in used:
                    continue
                # a spelling in use already costs no permanent name: worth one slot read
                rank = (sum(tables[m].steps(hashes[c], name in early) for m in homes[name]) + (c not in held), at)
                if best is None or rank < best[0]:
                    best = rank, c
                    if rank[0] == 0:
                        break
            if best is None or len(best[1]) >= len(name):
                raise ShrinkError('no profitable identifier for entry constraints')
            result[name] = best[1]
            held.add(best[1])
            for m in homes[name]:
                tables[m].add(best[1])
        targets = sorted(held)
        unavailable |= held
    for name in sorted(mapping.keys() - result.keys(), key=lambda name: (-len(conflicts[name]), name)):
        used = {result[other] for other in conflicts[name] if other in result}
        target = next((target for target in targets if target not in used), None)
        if target is None:
            target = next(fresh)
            while target in unavailable:
                target = next(fresh)
            targets.append(target)
        if len(target) >= len(name):
            raise ShrinkError('no profitable identifier for entry constraints')
        result[name] = target
    return result


def transform(source, mapping, allow_reuse=False):
    """Apply a mapping produced by make_mapping; preserve every physical line and comment."""
    if not allow_reuse and len(set(mapping.values())) != len(mapping):
        raise ShrinkError('replacement names must be unique')
    if allow_reuse:
        active = _lexical_names(source) & mapping.keys()
        if len({mapping[name] for name in active}) != len(active):
            raise ShrinkError('replacement names collide in a lexical namespace')
    for before, after in mapping.items():
        if not before.isidentifier() or not after.isidentifier() or keyword.iskeyword(after):
            raise ShrinkError('invalid replacement identifier')
    starts = [0]
    for line in source.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    edits = []
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        replacement = None
        if token.type == tokenize.NAME and token.string in mapping:
            replacement = mapping[token.string]
        elif token.type == tokenize.STRING:
            value = ast.literal_eval(token.string)
            if isinstance(value, str) and value in mapping:
                replacement = ascii(mapping[value])
        if replacement is not None:
            # Strings containing newlines cannot be exact identifier strings, but reject a
            # manually supplied mapping rather than silently invalidating a source line map.
            if token.start[0] != token.end[0]:
                raise ShrinkError('cannot replace a multiline token')
            begin = starts[token.start[0] - 1] + token.start[1]
            end = starts[token.end[0] - 1] + token.end[1]
            edits.append((begin, end, replacement))
    for begin, end, replacement in reversed(edits):
        source = source[:begin] + replacement + source[end:]
    return source


def keyword_names(sources):
    """Every name some call passes as a keyword argument."""
    return set(node.arg for source in sources for node in ast.walk(ast.parse(source))
               if isinstance(node, ast.keyword) and node.arg)


def letter_parameters(source, keywords=()):
    """Name the parameters of every top-level function a, b, c, ... in order, line structure kept.

    A code object stores its parameter names, so functions that agree on them store fewer strings
    in the pack. A local that already has the wanted letter takes a parameter's old name. A letter
    the function reads as a global is passed over. Functions with an inner scope, * arguments or
    a parameter passed by keyword somewhere (keywords) are left alone."""
    starts = [0]
    for line in source.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    inner = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda, ast.ListComp,
             ast.SetComp, ast.DictComp, ast.GeneratorExp)
    edits = []
    for fn in ast.parse(source).body:
        if not isinstance(fn, ast.FunctionDef) or fn.decorator_list:
            continue
        nodes = [node for node in ast.walk(fn) if node is not fn]
        spec = fn.args
        old = [arg.arg for arg in spec.posonlyargs + spec.args]
        if not old or spec.vararg or spec.kwarg or spec.kwonlyargs or set(old) & set(keywords) or \
                any(isinstance(node, inner) for node in nodes):
            continue
        names = [node for node in nodes if isinstance(node, ast.Name)]
        outside = set(name for node in nodes if isinstance(node, ast.Global) for name in node.names)
        local = set(old) | set(node.id for node in names if not isinstance(node.ctx, ast.Load))
        caught = set(node.name for node in nodes if isinstance(node, ast.ExceptHandler) and node.name)
        local = (local | caught) - outside
        outside |= set(node.id for node in names) - local
        # a default is read outside the function: its names are globals whatever they are called
        defaults = set(id(node) for value in spec.defaults for node in ast.walk(value))
        want = [c for c in string.ascii_lowercase if c not in outside][:len(old)]
        if len(want) < len(old):
            continue
        swap = dict(zip(old, want))
        spare = [name for name in old if name not in want]
        for name in want:
            if name in local and name not in swap:
                swap[name] = spare.pop(0)
        if set(swap) & caught:              # its position is not in the tree
            continue
        for node in names + spec.posonlyargs + spec.args:
            name = node.arg if isinstance(node, ast.arg) else node.id
            if id(node) not in defaults and swap.get(name, name) != name:
                begin = starts[node.lineno - 1] + node.col_offset
                if source[begin:begin + len(name)] != name:
                    raise ShrinkError('a name is not where the tree says')
                edits.append((begin, begin + len(name), swap[name]))
    for begin, end, name in sorted(edits, reverse=True):
        source = source[:begin] + name + source[end:]
    return source


def shrink_sources(sources, reserved=(), reuse=False, extra_sources=(), local_names=False,
                   seeds=None, spread=False):
    """Return ({module: transformed source}, mapping), deterministic across dict order.
    spread (with reuse): choose spellings by their hashes, see coalesce_mapping.
    seeds: {module: names} that hold a project module at run time (e.g. parse.SESS)."""
    mapping = make_mapping(sources, reserved, local_names, seeds)
    extra_sources = tuple(extra_sources)
    # Entry/probe text is transformed with the same map later. Its user-facing
    # strings are not reflection metadata and must never become identifiers.
    for source in extra_sources:
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                mapping.pop(node.value, None)
    aliases = import_aliases(sources, mapping, extra_sources) if reuse and spread else {}
    if reuse:
        mapping = coalesce_mapping(sources, mapping, extra_sources, reserved, spread, aliases)
    out = {name: transform(source, mapping, allow_reuse=reuse) for name, source in sources.items()}
    for name in aliases:
        out[name] = alias_imports(out[name], aliases[name])
    return out, mapping
