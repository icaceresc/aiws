"""Child entry point. The caller launches this file with Python -I -S -B."""

import importlib.util
import inspect
import json
import os
import sys
from pathlib import Path
from types import FunctionType
from types import CodeType


def unittest_snapshot(unittest, result):
    from unittest import async_case

    modules = tuple(
        getattr(unittest, name) for name in ("case", "suite", "loader", "result", "runner", "util")
    ) + (unittest, async_case)
    classes = {
        value for module in modules for value in vars(module).values()
        if isinstance(value, type) and value.__module__ == module.__name__
    }
    result_class = type(result)
    classes.add(result_class)
    bases = result_class.__bases__
    result_methods = {
        name for owner in (result_class, unittest.TestResult) for name, value in vars(owner).items()
        if callable(value) or isinstance(value, (staticmethod, classmethod))
    }
    result_attrs = set(vars(result))

    def implementation(value):
        if isinstance(value, (staticmethod, classmethod)):
            value = value.__func__
        return value.__code__ if isinstance(value, FunctionType) else None

    attributes = tuple(
        (owner, name, value, implementation(value))
        for owner in (*modules, *classes) for name, value in vars(owner).items()
        if name != "__warningregistry__"
    )
    keys = tuple((owner, frozenset(vars(owner)) - {"__warningregistry__"})
                 for owner in (*classes, unittest.result))
    missing = object()

    def verify():
        if (
            type(result) is not result_class or result_class.__bases__ != bases
            or (set(vars(result)) - result_attrs) & result_methods
            or any(sys.modules.get(module.__name__) is not module for module in modules)
            or any(
                set(vars(owner)) - {"__warningregistry__"} != names for owner, names in keys
            ) or any(
                vars(owner).get(name, missing) is not value or implementation(value) is not code
                for owner, name, value, code in attributes
            )
        ):
            raise ValueError("unittest implementation changed during the run")

    return verify


def test_result(unittest, counts, lines=None, origin=None):
    """`lines` (JP-11): control-file line numbers of the frames that raised an AssertionError, kept only when the
    frame runs a test function loaded from the exported control file (`origin` = (path, code objects))."""
    class Result(unittest.TestResult):
        def startTest(self, test):
            counts["ran"] += 1
            super().startTest(test)

        def addFailure(self, test, err):
            self.record_exception(err)
            self.record_line(err)

        def addError(self, test, err):
            counts["errors"] += 1

        def addSubTest(self, test, subtest, err):
            if err is not None:
                self.record_exception(err)
                if issubclass(err[0], AssertionError):
                    self.record_line(err)

        def addSkip(self, test, reason):
            counts["skips"] += 1

        def addExpectedFailure(self, test, err):
            counts["expected_failures"] += 1

        def addUnexpectedSuccess(self, test):
            counts["unexpected_successes"] += 1

        @staticmethod
        def record_line(err):
            if lines is None or origin is None:
                return
            path, codes = origin
            frame_line = None
            tb = err[2]
            while tb is not None:
                code = tb.tb_frame.f_code
                if code in codes and Path(code.co_filename).resolve() == path:
                    frame_line = tb.tb_lineno
                tb = tb.tb_next
            if frame_line is not None:
                lines.append(frame_line)

        @staticmethod
        def record_exception(err):
            key = "failures" if issubclass(err[0], AssertionError) else "errors"
            counts[key] += 1

    return Result()


# JP-11 cycle 2 (RV11-A C1-F1): in claim-proof runs ("tests-lines") the test body may only exercise the code under
# test. These operations are DENIED (not merely recorded, so a test cannot detect the guard by its absence) while
# the selected tests run: any write, any read of a file inside the exported tree (source introspection), directory
# listing or change, processes, sockets, native code and object-graph introspection.
DENIED_EVENTS = ('os.remove', 'os.rename', 'os.rmdir', 'os.mkdir', 'os.listdir', 'os.scandir', 'os.chdir',
                 'os.chmod', 'os.symlink', 'os.link', 'os.truncate', 'os.utime', 'os.system', 'os.exec', 'os.spawn',
                 'os.posix_spawn', 'os.startfile', 'os.fork', 'os.kill', 'shutil.', 'subprocess.', 'socket.',
                 'ctypes.', 'gc.get_objects', 'gc.get_referrers', 'gc.get_referents', 'sys.addaudithook',
                 'sys.setprofile', 'sys.settrace', 'winreg.', 'msvcrt.', '_winapi.', 'sqlite3.', 'mmap.', 'pty.',
                 # JP-12: the checker's environment and further write paths (owner/flags/xattrs, DLL search path,
                 # temporary files, file locks).
                 'os.putenv', 'os.unsetenv', 'os.chown', 'os.lchown', 'os.chflags', 'os.lchflags', 'os.setxattr',
                 'os.removexattr', 'os.mkfifo', 'os.mknod', 'os.add_dll_directory', 'tempfile.', 'fcntl.',
                 'os.lockf', 'os.posix_fadvise', 'os.copy_file_range', 'os.splice', 'os.sendfile',
                 # JP-12 cycle 2: no new threads of execution while agent code runs.
                 '_thread.start_new_thread', 'os.register_at_fork')
# JP-12 (RV11-T2, JP-11 declared limit 4): `os.open` reports `mode` None and the flags as an integer, so the flags
# decide whether an `open` event writes.
# RV12-A F1: frame acquisition events (VF on Python 3.13: walking an obtained frame through f_back / f_locals /
# f_globals raises no event, obtaining one does).
FRAME_EVENTS = ('sys._getframe', 'sys._current_frames', 'sys._getframemodulename')
# JP-12 cycle 2 (RV12-A2 C1-F1): standard-library functions that hand frames (or frame-walking power) to their caller.
# A frame request is denied when the standard-library function called directly by tree code is one of these.
FRAME_API = {'traceback.py': frozenset({'walk_stack', 'walk_tb'}), 'inspect.py': None,
             '__init__.py@logging': frozenset({'<lambda>', 'currentframe'}), 'base_tasks.py': None, 'bdb.py': None,
             'pdb.py': None, 'cgitb.py': None, 'trace.py': None, 'threading.py': None, 'code.py': None,
             'profile.py': None, 'cprofile.py': None, 'doctest.py': None, 'tracemalloc.py': None}
FRAME_ATTRS = frozenset({'tb_frame', 'gi_frame', 'cr_frame', 'ag_frame', 'f_back', 'gi_code', 'cr_code', 'ag_code'})
WRITE_FLAGS = 0
for _flag in ('O_WRONLY', 'O_RDWR', 'O_APPEND', 'O_CREAT', 'O_TRUNC', 'O_EXCL', 'O_TEMPORARY', 'O_TMPFILE'):
    WRITE_FLAGS |= getattr(os, _flag, 0)


def _import_read(frame, find_and_load, get_data, get_code):
    """True when an `open` event comes from the import system loading a module's source: the reading frame is
    `FileLoader.get_data`, called by `SourceLoader.get_code`, inside an import statement (`_find_and_load`). A test
    that calls a loader directly is not an import and stays denied (JP-11 RV11-A C1-F1 oracles)."""
    while frame is not None and frame.f_code is not get_data:
        frame = frame.f_back
    if frame is None or frame.f_back is None or frame.f_back.f_code is not get_code:
        return False
    for _ in range(64):
        frame = frame.f_back
        if frame is None:
            return False
        if frame.f_code is find_and_load:
            return True
    return False


def _frame_api(frame):
    name = frame.f_code.co_filename.replace('\\', '/').casefold()
    base = name.rsplit('/', 1)[-1]
    key = base + '@' + name.rsplit('/', 2)[-2] if base == '__init__.py' and name.count('/') >= 1 else base
    if key not in FRAME_API:
        return False
    names = FRAME_API[key]
    return names is None or frame.f_code.co_name in names


def install_guard(tree):
    """Install the claim-proof audit hook. JP-12 cycle 2: it is permanent and has no off switch (RV12-A F1 and C1-F1
    turned a mutable activation flag off through frames); it applies to every event raised while code loaded from
    the exported tree is on the call stack, so the runner's own work before and after the run is unaffected."""
    root = str(Path(tree).resolve()).casefold()
    bootstrap = sys.modules['_frozen_importlib']
    external = sys.modules['_frozen_importlib_external']
    find_and_load = bootstrap._find_and_load.__code__
    get_data = external.FileLoader.get_data.__code__
    get_code = external.SourceLoader.get_code.__code__
    fill_cache = external.FileFinder._fill_cache.__code__
    inside = [False]
    src = root + ('\\' if '\\' in root else '/') + 'src'

    origins = {}

    def in_tree(frame):
        """True when the Python frame runs code loaded from the exported tree."""
        filename = frame.f_code.co_filename
        if filename not in origins:
            try:
                name = str(Path(filename).resolve()).casefold()
            except (OSError, ValueError, TypeError):
                name = None  # unknown origin: treat as agent code (fail closed)
            origins[filename] = name is None or name == root or name.startswith((root + '\\', root + '/'))
        return origins[filename]

    def agent_on_stack(frame):
        while frame is not None:
            if in_tree(frame):
                return True
            frame = frame.f_back
        return False

    def frame_denied(frame):
        """A frame request is denied when tree code makes it itself, or through a standard-library function that
        hands frames to its caller (FRAME_API); logging's own caller lookup or unittest's traceback handling, called
        on behalf of tree code, still work."""
        called = None
        while frame is not None:
            if in_tree(frame):
                return called is None or _frame_api(called)
            called = frame
            frame = frame.f_back
        return False

    def hook(event, args):
        if inside[0]:
            return
        inside[0] = True
        try:
            caller = sys._getframe(1)
            if event in FRAME_EVENTS or (event == 'object.__getattr__' and len(args) > 1 and args[1] in FRAME_ATTRS):
                if frame_denied(caller):
                    raise PermissionError('AIEWS claim-proof run: frame access is not allowed')
                return
            if not agent_on_stack(caller):
                return
        finally:
            inside[0] = False
        if event == 'open':
            path, mode = (args[0], args[1]) if len(args) > 1 else (args[0], 'r')
            flags = args[2] if len(args) > 2 and type(args[2]) is int else 0
            writing = isinstance(mode, str) and any(flag in mode for flag in 'wax+')
            if isinstance(mode, int) or writing or flags & WRITE_FLAGS:
                raise PermissionError('AIEWS claim-proof run: writes are not allowed')
            if isinstance(path, (str, bytes)) and not isinstance(path, int):
                text = path.decode('utf-8', 'replace') if isinstance(path, bytes) else path
                try:
                    resolved = str(Path(text).resolve()).casefold()
                except (OSError, ValueError):
                    resolved = text.casefold()
                if resolved == root or resolved.startswith(root + '\\') or resolved.startswith(root + '/'):
                    inside[0] = True
                    try:
                        # RV12-A F4: lazy imports only of the code under test (`src/`), never of test helpers.
                        allowed = (resolved.endswith('.py') and resolved.startswith((src + '\\', src + '/'))
                                   and _import_read(sys._getframe(1), find_and_load, get_data, get_code))
                    finally:
                        inside[0] = False
                    if not allowed:
                        raise PermissionError('AIEWS claim-proof run: reading the exported tree is not allowed')
            return
        if event in ('os.listdir', 'os.scandir'):
            # JP-12 cycle 1: the import system's own directory listing (`FileFinder._fill_cache`) of the code under
            # test, so a lazy import of a package not yet seen works; any other listing stays denied.
            inside[0] = True
            try:
                caller = sys._getframe(1)
                target = args[0] if args and isinstance(args[0], str) else ''
                resolved = str(Path(target).resolve()).casefold() if target else ''
                allowed = (caller.f_code is fill_cache and (resolved == src or resolved.startswith((src + '\\', src + '/'))))
            except (OSError, ValueError):
                allowed = False
            finally:
                inside[0] = False
            if allowed:
                return
        if event.startswith(DENIED_EVENTS):
            raise PermissionError('AIEWS claim-proof run: ' + event + ' is not allowed')
    sys.addaudithook(hook)


def run_tests(tree, test, with_lines=False):
    import unittest
    from unittest.async_case import IsolatedAsyncioTestCase

    test, separator, method = test.partition('::')

    counts = dict.fromkeys(("ran", "failures", "errors", "skips", "expected_failures",
                           "unexpected_successes"), 0)
    failed_lines = [] if with_lines else None
    origin_codes = set()
    result = test_result(unittest, counts, failed_lines, (( tree / test).resolve(), origin_codes))
    verify_unittest = unittest_snapshot(unittest, result)
    counter_names = frozenset(counts)
    sys.path.extend((str(tree / "src"), str(tree)))
    path = tree / test
    module = test[:-3].replace("/", ".")
    spec = importlib.util.find_spec(module)
    if spec is None or Path(spec.origin).resolve() != path.resolve():
        raise ValueError("test import does not resolve to the exported file")
    suite = unittest.TestLoader().loadTestsFromName(module)
    def leaves(value):
        # Real loader suites are iterable TestSuite instances. Keep opaque
        # runnable test doubles on the original run/integrity-check path.
        if not isinstance(value, unittest.TestSuite):
            return
        for item in value:
            if isinstance(item, unittest.TestSuite):
                yield from leaves(item)
            else:
                yield item
    ordinary_codes = set()
    for item in leaves(suite):
        function = getattr(type(item), getattr(item, '_testMethodName', ''), None)
        if inspect.isasyncgenfunction(function):
            raise ValueError('async generator tests are not executed by unittest')
        if inspect.iscoroutinefunction(function):
            if not isinstance(item, IsolatedAsyncioTestCase):
                raise ValueError('coroutine tests require IsolatedAsyncioTestCase')
        elif isinstance(function, FunctionType):
            ordinary_codes.add(function.__code__)
        if isinstance(function, FunctionType):
            origin_codes.add(function.__code__)
    if separator:
        policy_spec = importlib.util.spec_from_file_location('_trusted_method_policy',
                                                             Path(__file__).with_name('methods.py'))
        policy = importlib.util.module_from_spec(policy_spec)
        policy_spec.loader.exec_module(policy)
        owner, node = policy.method_node(path.read_text(encoding='utf-8'), method)
        compiled = compile(path.read_bytes(), str(path), 'exec')
        owner_code = next(value for value in compiled.co_consts if isinstance(value, CodeType)
                          and value.co_name == owner.name)
        expected_code = next(value for value in owner_code.co_consts if isinstance(value, CodeType)
                             and value.co_name == method and value.co_firstlineno == node.lineno)
        selected = [item for item in leaves(suite) if item.id().rsplit('.', 1)[-1] == method]
        if len(selected) != 1:
            raise ValueError('method must select exactly one test')
        selected_test = selected[0]

        def verify_method():
            cls = type(selected_test)
            function = vars(cls).get(method)
            bound = object.__getattribute__(selected_test, method)
            if (cls.__module__ != module or cls.__qualname__ != owner.name
                    or not isinstance(function, FunctionType) or getattr(bound, '__func__', None) is not function
                    or function.__code__ != expected_code
                    or function.__code__.co_firstlineno != node.lineno
                    or Path(function.__code__.co_filename).resolve() != path.resolve()):
                raise ValueError('executed method does not match the pinned AST node')
        verify_method()
        suite = unittest.TestSuite(selected)
    verify_unittest()
    def forbid_unawaited(frame, event, returned):
        if (event == 'return' and frame.f_code in ordinary_codes
                and (inspect.isawaitable(returned) or inspect.isasyncgen(returned))):
            if inspect.iscoroutine(returned):
                returned.close()
            raise ValueError('ordinary tests must not return an unawaited coroutine')
    sys.setprofile(forbid_unawaited)
    if with_lines:
        install_guard(tree)  # permanent from here on (JP-12 cycle 2)
    try:
        suite.run(result)
    finally:
        sys.setprofile(None)
    if separator:
        verify_method()
    verify_unittest()
    if (
        counts.keys() != counter_names or counts["ran"] != result.testsRun
        or any(type(count) is not int or count < 0 for count in counts.values())
    ):
        raise ValueError("test counters changed during the run")
    if with_lines:
        return {"counts": counts.copy(), "lines": sorted(set(failed_lines))}
    return counts.copy()


def collect(tree, probe):
    source = Path(probe)
    namespace = {"__file__": str(source), "__name__": "_aiews_contract_collect"}
    sys.path.extend((str(tree / "src"), str(tree)))
    exec(compile(source.read_bytes(), str(source), "exec"), namespace)
    return namespace["collect"]()


def main():
    mode, tree, source, result = sys.argv[1:]
    write_json = json.dumps
    # JP-12 cycle 2: the result channel is opened before any agent code runs, and every result carries the nonce the
    # verifier sent on stdin (a forged line without it is rejected by `execute.read_result`).
    nonce = sys.stdin.buffer.readline().strip().decode('ascii')
    descriptor = os.open(result, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_BINARY', 0))
    if mode in ("tests", "tests-lines"):
        observation = run_tests(Path(tree), source, with_lines=mode == "tests-lines")
    else:
        observation = collect(Path(tree), source)
    data = write_json({"nonce": nonce, "result": observation}, allow_nan=False, separators=(",", ":")).encode("utf-8")
    os.write(descriptor, data + b"\n")
    os.close(descriptor)


if __name__ == "__main__":
    main()
