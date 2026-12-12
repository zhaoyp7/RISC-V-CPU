#!/usr/bin/env python3
"""Finish or collect outstanding report experiments, with one local commit per result."""

import fcntl
import os
from pathlib import Path
import subprocess
import sys
import time

from run_experiment import ROOT, OUTPUT, SENSITIVITY, ABLATION, check_resources, timestamp


HERE = Path(__file__).resolve().parent
TOTAL = len(SENSITIVITY) + len(ABLATION)
GIT_ENV = dict(os.environ, GIT_TERMINAL_PROMPT='0', GIT_ASKPASS='/bin/false',
               SSH_ASKPASS='/bin/false', SSH_ASKPASS_REQUIRE='never')
COMMIT_HOOKS = ('pre-commit', 'prepare-commit-msg', 'commit-msg', 'post-commit',
                'post-index-change', 'reference-transaction')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True, env=GIT_ENV,
                                   stdin=subprocess.DEVNULL, start_new_session=True, timeout=30).strip()


def git_setting(key, as_bool=False):
    args = ['git', 'config', '--type=bool', '--get', key] if as_bool else ['git', 'config', '--get', key]
    result = subprocess.run(args, cwd=ROOT, text=True, env=GIT_ENV, stdin=subprocess.DEVNULL,
                            capture_output=True, start_new_session=True, timeout=30)
    if result.returncode == 1:
        return None
    result.check_returncode()
    return result.stdout.strip()


def commit_blocker(paths):
    """Only run unattended Git writes when the repository permits a local commit."""
    if git_setting('commit.gpgsign', as_bool=True) == 'true':
        return 'Git commit signing is enabled and may need confirmation'
    fsmonitor = git_setting('core.fsmonitor')
    if fsmonitor is not None and fsmonitor.lower() not in {'false', 'no', 'off', '0'}:
        return 'Git fsmonitor is enabled and may start an external process'
    hooks = Path(git('rev-parse', '--git-path', 'hooks'))
    for name in COMMIT_HOOKS:
        hook = ROOT / hooks / name
        if hook.is_file() and os.access(hook, os.X_OK):
            return f'Git hook may need confirmation: {name}'
    for entry in ('HEAD', 'index', 'objects', 'logs', 'refs/heads'):
        target = ROOT / git('rev-parse', '--git-path', entry)
        existing = target
        while not existing.is_dir():
            existing = existing.parent
        if not os.access(existing, os.W_OK | os.X_OK) or (target.exists() and not os.access(target, os.W_OK)):
            return f'Git write permission unavailable: {entry}'
    for line in git('check-attr', 'filter', '--', *paths).splitlines():
        if line.rsplit(': ', 1)[-1] not in {'unspecified', 'unset'}:
            return f'Git filter may start an external process: {line}'
    return None


def commit_paths(message, paths):
    reason = commit_blocker(paths)
    if reason:
        progress(f'Skipping unattended commit, results saved: {reason}')
        return False
    git('var', 'GIT_AUTHOR_IDENT')
    git('var', 'GIT_COMMITTER_IDENT')
    git('add', '--', *paths)
    git('diff', '--cached', '--check', '--', *paths)
    print(git('commit', '-m', message, '--', *paths), flush=True)
    return True


def committed(relative):
    return subprocess.run(['git', 'cat-file', '-e', 'HEAD:' + relative], cwd=ROOT,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def progress(message):
    count = sum(committed(f'final-report/results/{category}/{case}.json')
                for category, cases in [('sensitivity', SENSITIVITY), ('ablation', ABLATION)] for case in cases)
    print(timestamp(), f'{count}/{TOTAL} ({count / TOTAL:.0%})', message, flush=True)


def finish_case(category, case):
    relative = f'final-report/results/{category}/{case}.json'
    if committed(relative):
        return
    progress(f'Waiting for or finishing {case}')
    with (OUTPUT / f'{case}.lock').open('a') as lock:
        while True:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                check_resources()
                time.sleep(10)
        if not committed(relative):
            from run_experiment import measure
            measure(case)
    with (OUTPUT / 'record.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if committed(relative):
            return
        subprocess.run([sys.executable, str(HERE / 'record_result.py'), case], cwd=ROOT, check=True)
        paths = [relative, 'final-report/results.md']
        if category == 'ablation' and git('diff', '--name-only', '--', 'docs/perf-log.md'):
            paths.append('docs/perf-log.md')
        if not commit_paths(f'exp: record final report {case} measurement', paths):
            raise RuntimeError('unattended commit skipped')
    progress(f'Committed {case}')


def main():
    if git('branch', '--show-current') != 'main':
        raise RuntimeError('The experiment result commits belong on the current main branch')
    OUTPUT.mkdir(parents=True, exist_ok=True)
    failures = []
    with (OUTPUT / 'batch.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            progress('A batch is already collecting these results')
            return
        for category, cases in [('sensitivity', SENSITIVITY), ('ablation', ABLATION)]:
            for case in cases:
                try:
                    finish_case(category, case)
                except (OSError, RuntimeError, subprocess.SubprocessError) as error:
                    failures.append(case)
                    progress(f'{case}: {error}')
        if failures:
            raise SystemExit('Outstanding measurements: ' + ', '.join(failures))
        finish_figures()
        progress('All requested results have individual local commits')


def finish_figures():
    paths = ['final-report/sensitivity.svg', 'final-report/sensitivity.csv', 'final-report/results.md']
    if all(committed(relative) for relative in paths[:2]):
        return
    environment = dict(os.environ, MPLCONFIGDIR='/tmp/final-report-mpl')
    package_dir = '/tmp/final-report-plot'
    if Path(package_dir, 'matplotlib').is_dir():
        environment['PYTHONPATH'] = os.pathsep.join(filter(None, (package_dir, environment.get('PYTHONPATH'))))
    subprocess.run([sys.executable, str(HERE / 'plot_results.py')], cwd=ROOT, env=environment, check=True)
    if not commit_paths('docs: add final report sensitivity figures', paths):
        raise SystemExit('Figures saved, unattended commit skipped')


if __name__ == '__main__':
    # The unit fixture launches its own subprocesses and inherits the settings.
    os.environ.setdefault('APPIMAGE_EXTRACT_AND_RUN', '1')
    os.environ.setdefault('CPU_UNIT_JOBS', '1')
    main()
