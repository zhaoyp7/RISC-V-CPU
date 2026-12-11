#!/usr/bin/env python3
"""Build and measure one isolated final-report configuration with the course tools."""

import argparse
from collections import Counter
import datetime
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'build/final-report-experiments'
BASE_TAG = 'main-freq-510-opt-20261105'
MEASURED_SOURCE = '0c9c1b6d7b8c5e16c61e01fffa742dc729e26bc6'
PROFILE = ROOT / 'tools/perf_stats/profiles/main-frequency-510-opt-20261105.json'
RAM_SOURCE = ROOT / 'scripts/ram/sram_fakeram.sv'
SENSITIVITY = {
    'rob16': ('--rob', '16'), 'rob64': ('--rob', '64'),
    'prf48': ('--prf', '48'), 'prf56': ('--prf', '56'), 'prf96': ('--prf', '96'),
    'cache-off': ('--line-cache-enable', '0'),
    'cache4k': ('--line-cache-index-bits', '7'),
    'cache8k': ('--line-cache-index-bits', '8'),
}
ABLATION = {
    'prf-unbanked': 'prf.sv',
    'mul-plain-add': 'alu.sv',
    'dispatch-no-alu-bypass': 'student_top_ooo.sv',
}
ENV = dict(os.environ, APPIMAGE_EXTRACT_AND_RUN='1', CPU_UNIT_JOBS='1', PYTHONUNBUFFERED='1')


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def git_file(revision, path):
    return subprocess.check_output(['git', 'show', f'{revision}:{path}'], cwd=ROOT)


def timestamp():
    return datetime.datetime.now().astimezone().isoformat(timespec='seconds')


def save(path, data):
    pending = path.with_suffix('.tmp')
    pending.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    pending.replace(path)


def load(path):
    return json.loads(path.read_text())


def check_resources():
    meminfo = Path('/proc/meminfo').read_text()
    available = int(re.search(r'^MemAvailable:\s+(\d+)', meminfo, re.M)[1])
    require(available >= 1024**2, 'Available RAM fell below 1 GiB')
    for filesystem in [ROOT, Path('/mnt/c')]:
        if filesystem.is_dir():
            volume = os.statvfs(filesystem)
            minimum = 30 if filesystem == Path('/mnt/c') else 5
            require(volume.f_bavail * volume.f_frsize >= minimum * 2**30,
                    f'{filesystem} free space fell below {minimum} GiB')


def run(command, logfile):
    check_resources()
    print(timestamp(), logfile.parent.name, logfile.name, flush=True)
    with logfile.open('w') as stream:
        process = subprocess.Popen(command, cwd=ROOT, env=ENV, stdout=stream,
                                   stderr=subprocess.STDOUT, start_new_session=True)
        try:
            while process.poll() is None:
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    check_resources()
        except BaseException:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
            raise
    return process.returncode


def checked_run(command, logfile):
    require(run(command, logfile) == 0, f'{logfile}: command failed')


def freeze(case, directory):
    source = directory / 'inputs/verilog'
    source.mkdir(parents=True, exist_ok=True)
    revision = subprocess.check_output(['git', 'rev-parse', BASE_TAG + '^{}'], cwd=ROOT, text=True).strip()
    filelist = git_file(revision, 'verilog/filelist.f').decode()
    entries = [entry for line in filelist.splitlines() if (entry := line.split('#', 1)[0].strip())]
    args = load(PROFILE)['generator_args'].copy()
    if case in SENSITIVITY:
        flag, value = SENSITIVITY[case]
        if flag in args:
            args[args.index(flag) + 1] = value
        else:
            args.extend((flag, value))
    for entry in entries:
        if entry == 'cpu_config.sv':
            continue
        path = f'verilog/{entry}'
        original = git_file(revision, path)
        require(original == git_file(MEASURED_SOURCE, path), f'Measured source mismatch: {path}')
        if ABLATION.get(case) == entry:
            if case == 'dispatch-no-alu-bypass':
                switch = b'.DISPATCH_ALU_BYPASS(1)'
                require(original.count(switch) == 1, 'Missing or ambiguous ALU bypass parameter')
                original = original.replace(switch, b'.DISPATCH_ALU_BYPASS(0)')
            else:
                original = git_file('9bf7020', path)
        (source / entry).write_bytes(original)
    require(RAM_SOURCE.read_bytes() == git_file(revision, 'scripts/ram/sram_fakeram.sv'),
            'SRAM model differs from the baseline')
    checked_run([sys.executable, 'tools/config_gen.py', *args, '--out', str(source / 'cpu_config.sv')],
                directory / 'config.log')
    filelist_path = source / 'filelist.f'
    filelist_path.write_text(filelist)
    inputs = {str((source / entry).relative_to(ROOT)): digest(source / entry) for entry in entries}
    inputs[str(RAM_SOURCE.relative_to(ROOT))] = digest(RAM_SOURCE)
    return source, filelist_path, revision, args, inputs


def read_perf(logfile, expected):
    text = logfile.read_text()
    rows = [{'case': name, 'instructions': int(instructions), 'cycles': int(cycles)}
            for name, instructions, cycles in re.findall(r'^(perf_\w+)\s+(\d+)\s+(\d+)\s+[\d.]+$', text, re.M)]
    require([row['case'] for row in rows] == expected and 'GEOMEAN' in text, 'Incomplete perf results')
    for row in rows:
        metric = load(ROOT / 'testcases' / row['case'] / 'metrics.json')['dynamic_instructions']
        require(row['instructions'] == metric and row['cycles'] > 0, f'Invalid perf row: {row}')
        row['ipc'] = row['instructions'] / row['cycles']
    return rows


def prune_generated_build_files(directory):
    sys.path.insert(0, str(ROOT / 'tools/unit'))
    from pch_cache import prune_verilator_pch
    for objects in directory.rglob('obj'):
        if not objects.is_dir() or objects.is_symlink():
            continue
        prune_verilator_pch(objects)
        for path in objects.iterdir():
            if path.suffix in {'.o', '.a', '.d'} and path.is_file() and not path.is_symlink():
                path.unlink()


def verify_simulator_geometry(source, build):
    macros = dict(re.findall(r'^\s*`define (CPU_\w+) (\d+)\s*$', (source / 'cpu_config.sv').read_text(), re.M))
    header = (build / 'obj/Vstudent_top___024root.h').read_text()
    prf = int(re.search(r'VlUnpacked<[^\n]+, (\d+)> student_top__DOT__u_backend__DOT__u_prf__DOT__regs;', header)[1])
    rob = int(re.search(r'/\*(\d+):0\*/ student_top__DOT__u_core__DOT__u_rob__DOT__entry_valid;', header)[1]) + 1
    cache = re.search(r'VlUnpacked<[^\n]+, (\d+)> student_top__DOT__gen_line_cache__DOT__u_cache__DOT__line_tag;', header)
    lines = int(cache[1]) if cache else 0
    expected_lines = (1 << int(macros['CPU_LINE_CACHE_INDEX_BITS'])) if macros['CPU_LINE_CACHE_ENABLE'] == '1' else 0
    require((rob, prf, lines) == (int(macros['CPU_ROB_DEPTH']), int(macros['CPU_PRF_SIZE']), expected_lines),
            'Elaborated simulator geometry differs from generated configuration')
    return dict(rob_entries=rob, prf_words=prf, line_cache_lines=lines)


def verify_synthesis(path, result):
    report = load(path)
    baseline_path = ROOT / load(PROFILE)['reused_opt_verification_artifact']
    baseline = load(baseline_path.parent / 'synth/opt/report.json')
    require(report['mode'] == 'opt' and report['timing']['timing_analyzed'], 'Expected complete opt report')
    for key in ('tools', 'abc_constraints', 'sram_model'):
        require(report[key] == baseline[key], f'Synthesis mismatch: {key}')
    for key in ('clock_port', 'clock_period_ns', 'input_delay_ns', 'output_delay_ns', 'input_transition_ns',
                'clock_transition_ns', 'clock_uncertainty_ns', 'output_load_ff', 'reset_value', 'clock_model',
                'interconnect', 'frequency_resolution_ns'):
        require(report['timing'][key] == baseline['timing'][key], f'Timing constraint mismatch: {key}')
    def libraries(report):
        return sorted((Path(item['path']).name, item['sha256']) for item in report['libraries'])
    require(libraries(report) == libraries(baseline), 'Synthesis libraries do not match the baseline')
    def memory_geometry(report):
        return Counter((x['module'], x['depth'], x['width'], x['area_um2'])
                       for x in report['area']['sram_instances'])
    require(memory_geometry(report) == memory_geometry(baseline), 'SRAM instances do not match the baseline')
    for item in report['libraries']:
        require(digest(item['path']) == item['sha256'], f"Library hash mismatch: {item['path']}")
    report_inputs = {str(Path(item['path']).relative_to(ROOT)): item['sha256'] for item in report['inputs']}
    require(report_inputs == result['source_inputs'], 'Synthesis inputs do not match frozen simulation inputs')
    summary = {key: value for key, value in report['area'].items() if key.endswith('_area_um2')}
    summary['area_um2'] = report['area']['area_um2']
    summary['fmax_mhz'] = report['timing']['estimated_fmax_mhz']
    summary['minimum_period_ns'] = report['timing']['minimum_period_ns']
    summary['critical_paths'] = [{key: value for key, value in p.items() if key != 'points'}
                                 for p in report['timing']['critical_paths']]
    summary['report_sha256'] = digest(path)
    summary['tools'] = report['tools']
    return summary


def measure(case):
    category = 'sensitivity' if case in SENSITIVITY else 'ablation'
    directory = OUTPUT / category / case
    directory.mkdir(parents=True, exist_ok=True)
    result_path = directory / 'result.json'
    if result_path.is_file() and load(result_path)['status'] in {'complete', 'functional_failure'}:
        print('Already measured:', case)
        return
    previous = load(result_path) if result_path.is_file() else {}
    result = dict(case=case, category=category, status='preparing', started_at=timestamp())
    save(result_path, result)
    try:
        source, filelist, revision, args, inputs = freeze(case, directory)
        suite = sorted(p for p in (ROOT / 'testcases').glob('correctness_*') if p.is_dir())
        perf_cases = sorted(p for p in (ROOT / 'testcases').glob('perf_*') if p.is_dir())
        require(len(suite) == 19 and len(perf_cases) == 6, 'Unexpected course testcase count')
        testcase_inputs = {str(p.relative_to(ROOT)): digest(p) for case_dir in suite + perf_cases
                           for p in sorted(case_dir.rglob('*')) if p.is_file()}
        tool_inputs = {path: digest(ROOT / path) for path in (
            'Makefile', 'config.mk', 'tools/config_gen.py', 'tools/yosys-wrap.sh', 'scripts/build.py',
            'scripts/sim.cpp', 'scripts/testcase.py', 'scripts/oj_io.py', 'scripts/synth.py', 'scripts/timing.py',
            'scripts/timing.tcl', 'scripts/fakeram.py', 'scripts/synth_report.py', 'cpu2026-tools-x86_64.AppImage')}
        result.update(base_commit=revision, source_inputs=inputs, generator_args=args, latency=10,
                      max_cycles=50000000, testcase_inputs=testcase_inputs, tool_inputs=tool_inputs, status='building')
        save(result_path, result)
        build = directory / 'build'
        reusable = (build / 'sim').is_file() and previous.get('sim_sha256') == digest(build / 'sim')
        reusable = reusable and all(previous.get(key) == result[key] for key in (
            'base_commit', 'source_inputs', 'generator_args', 'latency', 'max_cycles', 'testcase_inputs', 'tool_inputs'))
        if not reusable:
            checked_run(['make', 'build', f'FILELIST={filelist}', f'BUILD={build}', 'JOBS=2'], directory / 'build.log')
            prune_generated_build_files(directory)
        correctness = previous.get('correctness', {}).copy() if reusable else {}
        result.update(sim_sha256=digest(build / 'sim'), status='simulating', correctness=correctness,
                      actual_geometry=verify_simulator_geometry(source, build), current_test='perf')
        save(result_path, result)
        common = [f'SIM={build / "sim"}', 'LATENCY=10', 'MAX_CYCLES=50000000']
        perf_log = directory / 'perf.log'
        perf_reusable = reusable and perf_log.is_file() and previous.get('perf_log_sha256') == digest(perf_log)
        perf_code = 0 if perf_reusable else run(['make', 'perf', *common], perf_log)
        if perf_code == 0:
            result['benchmarks'] = read_perf(perf_log, [p.name for p in perf_cases])
            result['perf_log_sha256'] = digest(perf_log)
        save(result_path, result)
        for check in suite:
            log = directory / f'{check.name}.log'
            existing = result['correctness'].get(check.name, {})
            if existing.get('passed') and log.is_file() and existing.get('log_sha256') == digest(log):
                continue
            result['current_test'] = check.name
            save(result_path, result)
            code = run(['make', 'test', *common, f'Case={check.name}'], log)
            text = log.read_text()
            match = re.search(r'^PASS cycles=(\d+)$', text, re.M)
            result['correctness'][check.name] = dict(exit_code=code, cycles=int(match[1]) if match else None,
                                                    passed=code == 0 and bool(match), log_sha256=digest(log))
            save(result_path, result)
        result.pop('current_test', None)
        for path, sha in (inputs | testcase_inputs | tool_inputs).items():
            require(digest(ROOT / path) == sha, f'Input changed during experiment: {path}')
        if not all(row['passed'] for row in result['correctness'].values()) or perf_code != 0:
            result.update(status='functional_failure', perf_exit_code=perf_code, finished_at=timestamp())
            save(result_path, result)
            return
        result['ipc_geomean'] = math.exp(math.fsum(math.log(row['ipc']) for row in result['benchmarks']) / len(perf_cases))
        if category == 'ablation':
            result['status'] = 'unit_tests'
            save(result_path, result)
            checked_run([sys.executable, str(Path(__file__).with_name('ablation_units.py')), case, str(source), str(directory)],
                        directory / 'unit.log')
            prune_generated_build_files(directory)
            result['status'] = 'waiting_for_opt'
            save(result_path, result)
            with open('/tmp/riscv_cpu_synthesis.lock', 'a') as lock:
                while True:
                    try:
                        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        break
                    except BlockingIOError:
                        check_resources()
                        time.sleep(5)
                result.update(status='opt', opt_started_at=timestamp())
                save(result_path, result)
                checked_run(['make', 'synth', 'MODE=opt', f'FILELIST={filelist}', f'SYNTH_OUT={directory / "synth"}',
                             'CLOCK_PERIOD_NS=2.0', 'ABC_DRIVING_CELL=INVx1_ASAP7_75t_R', 'ABC_LOAD_FF=5.0'],
                            directory / 'opt.log')
            result['opt'] = verify_synthesis(directory / 'synth/opt/report.json', result)
        for path, sha in (inputs | testcase_inputs | tool_inputs).items():
            require(digest(ROOT / path) == sha, f'Input changed during experiment: {path}')
        result.update(status='complete', finished_at=timestamp())
        save(result_path, result)
    except BaseException as error:
        result.update(status='interrupted', error=str(error), finished_at=timestamp())
        save(result_path, result)
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=[*SENSITIVITY, *ABLATION])
    args = parser.parse_args()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with (OUTPUT / f'{args.case}.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        measure(args.case)
