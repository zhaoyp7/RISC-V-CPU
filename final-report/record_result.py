#!/usr/bin/env python3
"""Audit completed measurements, then write report tables and per-case evidence."""

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess

from run_experiment import (ROOT, OUTPUT, PROFILE, MEASURED_SOURCE, SENSITIVITY, ABLATION,
                            digest, git_file, load, require, read_perf, verify_simulator_geometry)


HERE = ROOT / 'final-report'
HISTORY = ROOT / 'build/three_hour_20261027'
BASELINE = 'freq_hint_phase_only_r4_20261105'
CDB_OFF = 'freq_prf_banked_read_b2_20261104'
LABELS = {
    'rob16': 'ROB16', 'rob64': 'ROB64', 'prf48': 'PRF48', 'prf56': 'PRF56', 'prf96': 'PRF96',
    'cache-off': '关闭行缓存配置', 'cache4k': '行缓存 4 KiB', 'cache8k': '行缓存 8 KiB',
    'prf-unbanked': '撤掉 PRF 分组读口', 'mul-plain-add': '撤掉乘法末级前缀进位',
    'dispatch-no-alu-bypass': '关闭派发直通 ALU',
}


def opt_values(report, path):
    require(report['mode'] == 'opt' and report['timing']['timing_analyzed'], f'Incomplete opt report: {path}')
    values = {key: report['area'][key] for key in ('area_um2', 'combinational_area_um2',
                                                    'sequential_area_um2', 'sram_area_um2')}
    values['fmax_mhz'] = report['timing']['estimated_fmax_mhz']
    values['report_sha256'] = digest(path)
    values['report_path'] = str(path.relative_to(ROOT))
    values['tools'] = report['tools']
    return values


def reused(artifact, revision, opt=False):
    directory = HISTORY / artifact
    config = load(directory / 'configuration.json')
    source_hashes = {}
    for item in config['inputs']:
        path = Path(item['path'])
        require(digest(path) == item['sha256'], f'Frozen input hash mismatch: {path}')
        rel = item['relative_path']
        if rel != 'verilog/cpu_config.sv':
            require(path.read_bytes() == git_file(revision, rel), f'Git source mismatch: {rel}')
        source_hashes[rel] = item['sha256']
    result = load(directory / 'results.json')
    require(len(result['correctness']) == 19 and len(result['benchmarks']) == 6, f'Incomplete simulation: {artifact}')
    require(digest(directory / 'sim_build/sim') == result['sim_sha256'], f'Wrong simulator: {artifact}')
    reproduced = read_perf(directory / 'perf.log', [row['case'] for row in result['benchmarks']])
    require(reproduced == result['benchmarks'], f'Perf log does not match {artifact}')
    result.update(artifact=str(directory.relative_to(ROOT)), source_commit=revision, source_inputs=source_hashes)
    if opt:
        path = directory / 'synth/opt/report.json'
        report = load(path)
        require(digest(path) == load(directory / 'opt-verification.json')['opt_report_sha256'], f'Report hash mismatch: {path}')
        require({item['path']: item['sha256'] for item in report['inputs']} ==
                {item['path']: item['sha256'] for item in config['inputs']}, f'Wrong synthesis inputs: {artifact}')
        result['opt'] = opt_values(report, path)
    return result


def collect_baseline():
    high_w2 = reused(BASELINE, MEASURED_SOURCE, opt=True)
    high_w1 = reused(BASELINE + '_w1', MEASURED_SOURCE)
    no_cdb = reused(CDB_OFF, 'de2dd7864707bc089120bbb2a2e3517b2ffdb56d', opt=True)
    w2_directory = ROOT / high_w2['artifact']
    config = 'inputs/verilog/cpu_config.sv'
    w2_config = (w2_directory / config).read_text()
    expected_w1 = w2_config.replace('--issue-width 2 ', '--issue-width 1 ', 1).replace('`define CPU_ISSUE_WIDTH 2', '`define CPU_ISSUE_WIDTH 1', 1)
    require(expected_w1 == (ROOT / high_w1['artifact'] / config).read_text(), 'High W1 changes more than width')
    require((ROOT / no_cdb['artifact'] / config).read_text() == w2_config, 'CDB comparison config mismatch')
    diffs = {name for name in high_w2['source_inputs'] if high_w2['source_inputs'][name] != no_cdb['source_inputs'][name]}
    require(diffs == {'verilog/cdb.sv'}, f'Unexpected CDB control differences: {diffs}')
    require(high_w2['benchmarks'] == no_cdb['benchmarks'], 'CDB comparison changed benchmark cycles')
    require(high_w2['opt']['report_sha256'] == load(PROFILE)['opt_report_sha256'], 'Final opt profile mismatch')
    reports = [load(ROOT / data['opt']['report_path']) for data in [high_w2, no_cdb]]
    for key in ('tools', 'abc_constraints', 'sram_model'):
        require(reports[0][key] == reports[1][key], f'CDB comparison mismatch: {key}')
    require(reports[0]['timing']['clock_period_ns'] == reports[1]['timing']['clock_period_ns'] == 2.0,
            'CDB comparison clock mismatch')
    def library_hashes(report):
        return Counter((Path(item['path']).name, item['sha256']) for item in report['libraries'])
    require(library_hashes(reports[0]) == library_hashes(reports[1]), 'CDB comparison libraries differ')
    for lib in reports[0]['libraries']:
        require(digest(lib['path']) == lib['sha256'], f"Baseline library differs: {lib['path']}")
    return dict(high_w2=high_w2, high_w1=high_w1, no_cdb_phase_copy=no_cdb)


def case_evidence(case):
    category = 'sensitivity' if case in SENSITIVITY else 'ablation'
    directory = OUTPUT / category / case
    result = load(directory / 'result.json')
    require(result['status'] in {'complete', 'functional_failure'}, f'{case}: experiment still incomplete')
    require(len(result['correctness']) == 19, f'{case}: incomplete correctness suite')
    require(set(result['correctness']) == {x.name for x in (ROOT / 'testcases').glob('correctness_*') if x.is_dir()},
            f'{case}: unexpected correctness cases')
    require(result['latency'] == 10 and result['max_cycles'] == 50000000, f'{case}: unexpected simulation limits')
    require(result['sim_sha256'] == digest(directory / 'build/sim'), f'{case}: simulator hash mismatch')
    require(result['base_commit'] == load(PROFILE)['source_commit'], f'{case}: incorrect baseline revision')
    for path, sha in (result['source_inputs'] | result['testcase_inputs']).items():
        require(digest(ROOT / path) == sha, f'{case}: artifact changed: {path}')
    for path, sha in result['tool_inputs'].items():
        if digest(ROOT / path) == sha:
            continue
        # Archived measurements predate promotion of the high-performance defaults.
        if path == 'tools/config_gen.py':
            historical = git_file(result['base_commit'], path)
            require(hashlib.sha256(historical).hexdigest() == sha, f'{case}: generator revision mismatch')
        else:
            raise RuntimeError(f'{case}: artifact changed: {path}')
    geometry = verify_simulator_geometry(directory / 'inputs/verilog', directory / 'build')
    require(result.get('actual_geometry', geometry) == geometry, f'{case}: geometry evidence differs')
    result['actual_geometry'] = geometry
    changed = set()
    for path in list(result['source_inputs']):
        if not path.startswith(str(directory.relative_to(ROOT))):
            continue
        name = Path(path).name
        if name != 'cpu_config.sv' and (ROOT / path).read_bytes() != git_file(result['base_commit'], f'verilog/{name}'):
            changed.add(name)
    require(changed == ({ABLATION[case]} if case in ABLATION else set()), f'{case}: unexpected RTL difference: {changed}')
    expected_args = load(PROFILE)['generator_args'].copy()
    if case in SENSITIVITY:
        flag, value = SENSITIVITY[case]
        if flag in expected_args:
            expected_args[expected_args.index(flag) + 1] = value
        else:
            expected_args.extend((flag, value))
    require(result['generator_args'] == expected_args, f'{case}: incorrect config arguments')
    config = subprocess.check_output(['python3', 'tools/config_gen.py', *expected_args, '--stdout'], cwd=ROOT)
    require(config == (directory / 'inputs/verilog/cpu_config.sv').read_bytes(), f'{case}: incorrect generated config')
    for name, detail in result['correctness'].items():
        log_path = directory / f'{name}.log'
        require(detail.get('log_sha256', digest(log_path)) == digest(log_path), f'{case}: correctness log changed: {name}')
        log = log_path.read_text()
        matched = re.search(r'^PASS cycles=(\d+)$', log, re.M)
        if detail['passed']:
            require(matched and detail['cycles'] == int(matched[1]) and 'Results: 1 passed, 0 failed' in log,
                    f'{case}: correctness evidence mismatch: {name}')
        else:
            detail['failure'] = next((line for line in log.splitlines() if 'FAIL:' in line), log.splitlines()[-1])
    if result['status'] == 'complete':
        require(all(item['passed'] for item in result['correctness'].values()), f'{case}: wrong result status')
        expected = sorted(x.name for x in (ROOT / 'testcases').glob('perf_*') if x.is_dir())
        require(result['benchmarks'] == read_perf(directory / 'perf.log', expected), f'{case}: perf evidence mismatch')
        require(math.isclose(result['ipc_geomean'], math.exp(math.fsum(math.log(x['ipc']) for x in result['benchmarks']) / 6)),
                f'{case}: incorrect IPC geometric mean')
        if category == 'ablation':
            path = directory / 'synth/opt/report.json'
            values = opt_values(load(path), path)
            require(values['report_sha256'] == result['opt']['report_sha256'], f'{case}: opt report changed')
            result['opt'].update(values)
            result['unit_log_sha256'] = digest(directory / 'unit.log')
    else:
        require(any(not x['passed'] for x in result['correctness'].values()) or result['perf_exit_code'] != 0,
                f'{case}: invalid failure status')
        result.pop('benchmarks', None)
    result['artifact'] = str(directory.relative_to(ROOT))
    result['changed_rtl'] = sorted(changed)
    result['testcases_commit'] = subprocess.check_output(['git', '-C', str(ROOT / 'testcases'), 'rev-parse', 'HEAD'], text=True).strip()
    require(result['testcases_commit'] == subprocess.check_output(['git', 'rev-parse', f'{result["base_commit"]}:testcases'],
                                                               cwd=ROOT, text=True).strip(), 'Unexpected testcase revision')
    return result


def write_baseline():
    result = collect_baseline()
    (HERE / 'baseline.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print('Verified final high W2/W1 and CDB ablation archives.')


def record_case(case):
    result = case_evidence(case)
    path = HERE / 'results' / result['category'] / (case + '.json')
    path.parent.mkdir(parents=True, exist_ok=True)
    (path).write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(case, result['status'], 'IPC', result.get('ipc_geomean'), 'opt', result.get('opt', {}).get('fmax_mhz'))


def percent(value, baseline):
    return f'{(value / baseline - 1) * 100:+.2f}%'


def result_link(result):
    return f'[数据](results/{result["category"]}/{result["case"]}.json)'


def number_passed(result):
    return sum(row['passed'] for row in result['correctness'].values())


def write_summary():
    reference = load(HERE / 'baseline.json')
    high = reference['high_w2']
    base_ipc, base_opt = high['ipc_geomean'], high['opt']
    results = {data['case']: data for path in (HERE / 'results').glob('*/*.json') if (data := load(path))}
    cases = [*SENSITIVITY, *ABLATION]
    total = len(cases)
    failures = sum(result['status'] == 'functional_failure' for result in results.values())
    outcome = f'其中 {failures} 个配置功能未通过，已归档失败证据。' if failures else ''
    lines = ['# 最终实验报告实验结果', '',
             f'新增测点已记录 **{len(results)}/{total}（{len(results) / total:.0%}）**。{outcome}'
             '每个新增测点有独立提交。测量条件和归档方式见[实验计划](README.md)，复用证据见[基线数据](baseline.json)。',
             '', '## 参数敏感度', '']
    if (HERE / 'sensitivity.svg').is_file():
        lines.extend(['![发射宽度、ROB、PRF 和缓存容量的 IPC 趋势](sensitivity.svg)',
                      '', '[趋势图数据 CSV](sensitivity.csv)', ''])
    lines.extend(['| 配置 | 正确性 | IPC 几何平均 | 相对高 W2 | 数据 |',
                  '| --- | ---: | ---: | ---: | --- |'])
    for label, key in [('高 W2 基线', 'high_w2'), ('高 W1（CDB2）', 'high_w1')]:
        ipc = reference[key]['ipc_geomean']
        lines.append(f'| {label} | 19/19 | {ipc:.6f} | {percent(ipc, base_ipc)} | 同源复用 |')
    for case in SENSITIVITY:
        result = results.get(case)
        if result is None:
            lines.append(f'| {LABELS[case]} | — | — | — | 待测 |')
        elif result['status'] == 'functional_failure':
            lines.append(f'| {LABELS[case]} | {number_passed(result)}/19 | — | — | 功能未通过，[日志明细]'
                         f'(results/sensitivity/{case}.json) |')
        else:
            ipc = result['ipc_geomean']
            lines.append(f'| {LABELS[case]} | {number_passed(result)}/19 | {ipc:.6f} | {percent(ipc, base_ipc)} | {result_link(result)} |')
    lines.extend(['', '关闭行缓存的对照还会切换 LSU 小读缓存、取指补行缓冲及部分访存队列。容量趋势比较只使用行缓存开启的 4、8、16 KiB 测点。',
                  '', '## 架构消融', '',
                  '变化统一按 **撤除版 ÷ 最终版 − 1** 计算。吞吐估计为 IPC × opt 频率。', '',
                  '| 配置 | IPC | opt MHz | 面积 µm² | 吞吐估计 | IPC / 频率 / 面积变化 | 数据 |',
                  '| --- | ---: | ---: | ---: | ---: | --- | --- |'])
    comparisons = [
        ('baseline', '最终版', high, '同源复用'),
        ('cdb', '撤掉 CDB 提示专用相位寄存器', reference['no_cdb_phase_copy'], '同源复用'),
    ] + [(case, LABELS[case], results.get(case), result_link(results[case]) if case in results else '待测') for case in ABLATION]
    for case, label, data, detail in comparisons:
        if data is None or 'opt' not in data:
            lines.append(f'| {label} | — | — | — | — | — | {detail} |')
            continue
        ipc, opt = data['ipc_geomean'], data['opt']
        fmax, area = opt['fmax_mhz'], opt['area_um2']
        change = '—' if case == 'baseline' else ' / '.join([percent(ipc, base_ipc), percent(fmax, base_opt['fmax_mhz']),
                                                             percent(area, base_opt['area_um2'])])
        lines.append(f'| {label} | {ipc:.6f} | {fmax:.3f} | {area:,.3f} | {ipc * fmax:.3f} | {change} | {detail} |')
    lines.extend(['', '### opt 面积分项（µm²）', '',
                  '| 配置 | 组合逻辑 | 时序逻辑 | SRAM |',
                  '| --- | ---: | ---: | ---: |'])
    for _, label, data, _ in comparisons:
        if data is not None and 'opt' in data:
            opt = data['opt']
            lines.append(f'| {label} | {opt["combinational_area_um2"]:,.3f} | '
                         f'{opt["sequential_area_um2"]:,.3f} | {opt["sram_area_um2"]:,.3f} |')
    lines.extend(['', '## 逐 benchmark IPC', '',
                  '原始指令数、周期数和正确性结果随各测点 JSON 提交。', '',
                  '| 配置 | median | multiply | qsort | rsort | towers | vvadd |',
                  '| --- | ---: | ---: | ---: | ---: | ---: | ---: |'])
    measured = [('高 W2 基线', high), ('高 W1', reference['high_w1']),
                ('撤掉 CDB 提示专用相位寄存器', reference['no_cdb_phase_copy'])]
    measured.extend((LABELS[case], results[case]) for case in cases if case in results and results[case]['status'] == 'complete')
    for name, row in measured:
        ipcs = ' | '.join(f'{entry["ipc"]:.6f}' for entry in row['benchmarks'])
        lines.append(f'| {name} | {ipcs} |')
    (HERE / 'results.md').write_text('\n'.join(lines) + '\n')


def sync_perf_log():
    """Add actual opt measurements to both performance tables, without moving the baseline."""
    path = ROOT / 'docs/perf-log.md'
    text = path.read_text()
    if '最终报告消融（相对 510.214 MHz 基线，均为独立实验）' not in text:
        text = text.replace('## 完整核心\n', '## 完整核心\n\n'
                            '最终报告消融（相对 510.214 MHz 基线，均为独立实验）详见[实验结果](../final-report/results.md)。\n', 1)
    for case in ABLATION:
        result_path = HERE / 'results/ablation' / (case + '.json')
        if not result_path.is_file():
            continue
        result = load(result_path)
        if result['status'] != 'complete':
            continue
        label = LABELS[case]
        if f'| 最终报告消融：{label} |' in text:
            continue
        opt = result['opt']
        link = f'[最终报告消融：{label}](../final-report/results/ablation/{case}.json)'
        date = result['finished_at'][:10]
        ipc, area, fmax = result['ipc_geomean'], opt['area_um2'], opt['fmax_mhz']
        core = f'| {date} | {link} | W2/32/64/8/2/16/1KB×2 + D$16KiB | {ipc:.6f} | {area:,.3f} (opt) | {fmax:.3f} (opt) | 独立消融，高 W2 19/19、六 perf 和改动模块专项通过 |'
        frequency = f'| 最终报告消融：{label} | {link} | {ipc:.6f} | — | — | — | {area:,.3f} | {fmax:.3f} |'
        pos = text.index('\nP2 基线 opt 综合：', text.index('## 完整核心'))
        text = text[:pos].rstrip() + '\n' + core + '\n' + text[pos:]
        pos = text.index('\n“—”表示对应配置', text.index('## 频率 / 面积实验对比'))
        text = text[:pos].rstrip() + '\n' + frequency + '\n' + text[pos:]
    path.write_text(text)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=['baseline', *SENSITIVITY, *ABLATION])
    args = parser.parse_args()
    if args.case == 'baseline':
        write_baseline()
    else:
        record_case(args.case)
    write_summary()
    if args.case in ABLATION:
        sync_perf_log()
