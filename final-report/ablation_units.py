"""Run the course unit fixtures against an isolated ablation source tree."""

import subprocess
import sys
from pathlib import Path

from run_experiment import ROOT


def test(directory, name, top, fixture, sources, defines=(), cxx_defines=()):
    command = [sys.executable, str(ROOT / 'tools/unit/build.py'), '--top', top,
               '--tb', str(ROOT / 'test' / fixture), '--out', str(directory / 'unit' / name),
               '--sources', *map(str, sources)]
    for key, value in defines:
        command.extend(('--define', f'{key}={value}'))
    for key, value in cxx_defines:
        command.extend(('--cxx-define', f'{key}={value}'))
    subprocess.run(command, cwd=ROOT, check=True)


def measure_prf(directory, rtl):
    sources = [rtl / name for name in ['rv32_defs.sv', 'cpu_config.sv', 'prf.sv']]
    for width, lanes in [(1, 1), (2, 2), (3, 2)]:
        defines = [('CPU_ISSUE_WIDTH', width), ('CPU_CDB_NUM', lanes), ('CPU_PRF_SIZE', 64)]
        cxx = [('TB_W', width), ('TB_R', lanes)]
        test(directory, f'prf-w{width}', 'prf', 'prf_test/prf_tb.cpp', sources, defines, cxx)
        test(directory, f'prf-predecoded-w{width}', 'prf_masked_test_top', 'prf_masked_test/prf_masked_tb.cpp',
             [*sources, ROOT / 'test/prf_masked_test/prf_masked_test_top.sv'], defines, cxx)


def measure_dispatch(directory, rtl):
    sources = [rtl / name for name in ['rv32_defs.sv', 'cpu_config.sv', 'if_defs.sv', 'alu.sv', 'divider.sv',
                                        'prf.sv', 'cdb.sv', 'issue_queue.sv', 'lsq.sv', 'lsu.sv', 'backend_ooo.sv']]
    wrapper = directory / 'store_capture_backend_top.sv'
    original = (ROOT / 'test/store_capture_test/store_capture_backend_top.sv').read_text()
    switch = '.DISPATCH_ALU_BYPASS(1)'
    if original.count(switch) != 1:
        raise RuntimeError('Unexpected backend unit wrapper')
    wrapper.write_text(original.replace(switch, '.DISPATCH_ALU_BYPASS(0)'))
    for width in (1, 2):
        defines = [('CPU_ISSUE_WIDTH', width), ('CPU_CDB_NUM', 2), ('CPU_RS_DEPTH', 8), ('CPU_LSQ_DEPTH', 8),
                   ('CPU_PRF_SIZE', 64), ('CPU_ROB_DEPTH', 32), ('EXECUTION_HINT_TEST', 1)]
        # The two direct-ALU timing fixtures specifically require the removed bypass.
        # The general backend, control bypass, memory hint and execution tests still run.
        cxx = [('TB_W', width), ('TB_STORE_CAPTURE', 1), ('TB_EXECUTION_HINT', 1),
               ('TB_CONTROL_BYPASS', 1), ('TB_MEMORY_HINT', 1)]
        test(directory, f'backend-w{width}', 'store_capture_backend_top', 'backend_test/backend_tb.cpp',
             [*sources, wrapper], defines, cxx)


if __name__ == '__main__':
    name, source, output = sys.argv[1:]
    rtl, directory = Path(source), Path(output)
    if name == 'prf-unbanked':
        measure_prf(directory, rtl)
    elif name == 'mul-plain-add':
        test(directory, 'booth-wallace', 'mul_booth_wallace', 'booth_multiplier_test/booth_multiplier_tb.cpp',
             [rtl / 'rv32_defs.sv', rtl / 'alu.sv'])
    elif name == 'dispatch-no-alu-bypass':
        measure_dispatch(directory, rtl)
    else:
        raise ValueError(name)
