import sys
import os
import contextlib
import subprocess
import shutil
import tempfile
import csv
import re
import decimal
import tqdm
import collections
import statistics
import copy
import tabulate
import matplotlib.pyplot as plt

NAME = sys.argv[1]

SOLVERS = ['gecode', 'chuffed', 'cp-sat']

TICKS = list(map(str, range(1, 11)))

ROOT_PATH = '.'

BASE_PATH = os.path.join(ROOT_PATH, 'puzzles', NAME)

DATA_PATH = os.path.join(BASE_PATH, 'media')

os.makedirs(DATA_PATH, exist_ok = True)

EXEC_PATH = os.path.join(ROOT_PATH, 'target', 'release')

ZINC_PATH = os.path.join(BASE_PATH, 'zinc')

ZINC_MZN_PATH = os.path.join(ZINC_PATH, 'model.mzn')

TUNE_UARCH_PATH_BASE = os.path.join(BASE_PATH, 'vtune')

KERNEL_SOLVE_VERSIONS = {
    'chain': ['0']
}

KERNEL_SOLVE_VERSIONS = KERNEL_SOLVE_VERSIONS.get(NAME, ['0', '1'])

KERNEL_UARCH_PS1_PATH = os.path.join(ROOT_PATH, 'kernel-uarch.ps1')

KERNEL_BENCH_CSV_PATH = os.path.join(BASE_PATH, 'kernel-bench.csv')

KERNEL_BENCH_STATISTICS_CSV_PATH = os.path.join(BASE_PATH, 'kernel-bench-statistics.csv')

SOLVER_UARCH_PS1_PATH = os.path.join(ROOT_PATH, 'solver-uarch.ps1')

GENERAL_UARCH_TIMEOUT = 60

SOLVER_BENCH_CSV_PATH = os.path.join(BASE_PATH, 'solver-bench.csv')

SOLVER_BENCH_TIMEOUT = 60

SOLVER_BENCH_COUNT = 5

SOLVER_BENCH_SETUP_TIME_PATTERN = re.compile(r'%%%mzn-stat:\s*initTime=([0-9.]+)')

SOLVER_BENCH_SOLVE_TIME_PATTERN = re.compile(r'%%%mzn-stat:\s*solveTime=([0-9.]+)')

TUNE_DISPLAY_METRICS = [
    [
        ('Elapsed Time', 0, 's'),
        ('Clockticks', 0, 'i'),
        ('Instructions Retired', 0, 'i'),
        ('CPI Rate', 0, 'd%'),
        ('MUX Reliability', 0, 'p%'),
    ],
    [
        ('Retiring', 0, 'd%'),
    ],
    [
        ('Front-End Bound', 0, 'd%'),
        ('Front-End Latency', 1, 'd%'),
        ('Front-End Bandwidth', 1, 'd%'),
    ],
    [
        ('Bad Speculation', 0, 'd%'),
        ('Branch Mispredict', 1, 'd%'),
    ],
    [
        ('Back-End Bound', 0, 'd%'),
        ('Memory Bound', 1, 'd%'),
        ('L1 Bound', 2, 'd%'),
        ('L2 Bound', 2, 'd%'),
        ('L3 Bound', 2, 'd%'),
        ('DRAM Bound', 2, 'd%'),
        ('Store Bound', 2, 'd%'),
        ('Core Bound', 1, 'd%'),
        ('Divider', 2, 'd%'),
        ('Serializing Operations', 2, 'd%'),
        ('Port Utilization', 2, 'd%')
    ]
]

ROOT_TEMPLATE_PATH = os.path.join(ROOT_PATH, 'template.md')

BASE_TEMPLATE_PATH = os.path.join(BASE_PATH, 'template.md')

BASE_README_PATH = os.path.join(BASE_PATH, 'README.md')

def run(command: list[str], capture: bool = False, stdout = None, stderr = None, text: bool = True, timeout: int | None = None, codes = [0]):
    """Measure peak committed bytes across a fresh Windows job, including child processes."""
    import msvcrt
    import win32api
    import win32con
    import win32event
    import win32job
    import win32process

    with contextlib.ExitStack() as stack:
        
        mode = 'w+' if text else 'w+b'

        if capture:
            stdout = stack.enter_context(tempfile.TemporaryFile(mode = mode))
            stderr = stack.enter_context(tempfile.TemporaryFile(mode = mode))

        job = win32job.CreateJobObject(None, 'arc-' + os.urandom(16).hex())
        stack.callback(job.Close)

        info_class = win32job.JobObjectExtendedLimitInformation
        limits = win32job.QueryInformationJobObject(job, info_class)
        limits['BasicLimitInformation']['LimitFlags'] |= win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        win32job.SetInformationJobObject(job, info_class, limits)

        stdin = stack.enter_context(open(os.devnull, 'rb'))
        stdout = sys.stdout if stdout is None else stdout
        stderr = sys.stderr if stderr is None else stderr

        startup = win32process.STARTUPINFO()
        startup.dwFlags = subprocess.STARTF_USESTDHANDLES
        handles = [msvcrt.get_osfhandle(stream.fileno()) for stream in (stdin, stdout, stderr)]
        startup.hStdInput, startup.hStdOutput, startup.hStdError = handles

        with contextlib.ExitStack() as inheritance:
            for handle in handles:
                if os.get_handle_inheritable(handle):
                    continue
                os.set_handle_inheritable(handle, True)
                inheritance.callback(os.set_handle_inheritable, handle, False)

            flags = win32con.CREATE_SUSPENDED | subprocess.CREATE_NEW_PROCESS_GROUP
            process, thread, _, _ = win32process.CreateProcess(None, subprocess.list2cmdline(command), None, None, True, flags, None, ROOT_PATH, startup)
            stack.callback(process.Close)
            stack.callback(thread.Close)

        try:
            win32job.AssignProcessToJobObject(job, process)
        except BaseException:
            win32api.TerminateProcess(process, 1)
            raise

        win32process.ResumeThread(thread)
        milliseconds = win32event.INFINITE if timeout is None else int(timeout * 1000)
        status = win32event.WaitForSingleObject(process, milliseconds)
        expired = status == win32event.WAIT_TIMEOUT

        if expired:
            win32job.TerminateJobObject(job, 1)
            win32event.WaitForSingleObject(process, win32event.INFINITE)

        returncode = win32process.GetExitCodeProcess(process)
        peak_memory = win32job.QueryInformationJobObject(job, info_class)['PeakJobMemoryUsed']

        if capture:
            stdout.seek(0)
            output = stdout.read()
            stderr.seek(0)
            errors = stderr.read()
        else:
            output = None
            errors = None

        if expired:
            raise subprocess.TimeoutExpired(command, timeout, output = output, stderr = errors)

        if returncode not in codes:
            raise subprocess.CalledProcessError(returncode, command, output = output, stderr = errors)

        result = subprocess.CompletedProcess(command, returncode, output, errors)
        
        result.peak_memory = peak_memory
        
    return result

def get_url_path(path: str) -> str:
    
    return os.path.relpath(path, start = BASE_PATH).replace('\\', '/')

def get_rust_bin_name(name: str):
    
    return f'{NAME}-{name}'

def get_rust_exe_path(name: str):
    
    return os.path.join(EXEC_PATH, get_rust_bin_name(name) + '.exe')

def get_zinc_dzn_name(tick: str):
    
    return f'data-{tick}.dzn'    

def get_zinc_dzn_path(tick: str):
    
    return os.path.join(ZINC_PATH, get_zinc_dzn_name(tick))

def get_zinc_fzn_name(name: str, tick: str):
    
    return f'model-{name}-{tick}.fzn'

def get_zinc_fzn_path(name: str, tick: str):
    
    return os.path.join(ZINC_PATH, get_zinc_fzn_name(name, tick))

def get_tune_out_path(name: str):
    
    return os.path.join(TUNE_UARCH_PATH_BASE, name)

def get_data_path(name: str):
    
    return os.path.join(DATA_PATH, name)

def rust_compile(name: str, **kwargs):
    
    name = get_rust_bin_name(name)
    
    command = ['cargo', 'build', '--bin', name, '--release']
    
    return run(command, **kwargs)

def rust_execute(name: str, *args, **kwargs):
    
    name = get_rust_exe_path(name)
    
    command = [name, *args]

    return run(command, **kwargs)

def zinc_compile(name: str, tick: str):
    
    dzn_path = get_zinc_dzn_path(tick)
    
    rust_execute('stage', '--tick', tick, '--path', dzn_path)
    
    fzn_path = get_zinc_fzn_path(name, tick)
    
    command = ['MINIZINC', '-c', '--solver', name, ZINC_MZN_PATH, dzn_path, '--fzn', fzn_path, '--no-output-ozn']
    
    run(command)
    
def zinc_execute(name: str, tick: str, **kwargs):
    
    fzn_path = get_zinc_fzn_path(name, tick)
    
    command = ['MINIZINC', '--solver', name, fzn_path, '--statistics']
    
    return run(command, **kwargs)

def tune_uarch(path: str, command: list[str]):

    if os.path.exists(path):
        shutil.rmtree(path)
        
    command = [
        'vtune', 
        '-collect', 'uarch-exploration', 
        '-no-summary', 
        '-duration', str(GENERAL_UARCH_TIMEOUT),
        '-result-dir', 
        path, 
        '--', 
        'cmd.exe', 
        '/c', 'start', '', 
        '/b', 
        '/wait', 
        '/affinity', 'FFF', 
        *command
    ]
        
    run(command, codes = [0, 4])
    

def tune_export(name: str) -> list[dict[str, str]]:
    
    path = get_tune_out_path(name)
    
    with tempfile.NamedTemporaryFile(mode = 'w+', encoding = 'utf-8', newline = '', suffix = '.csv', delete = True) as file:
        
        command = [
            'vtune', 
            '-report', 'summary', 
            '-format', 'csv',
            '-csv-delimiter', 'comma',
            '-report-knob show-issues=false',
            '-result-dir',
            path
        ]
    
        run(command, capture = False, stdout = file)
        
        file.seek(0)
        
        table = list(csv.DictReader(file))
        
    return table

def tune_display(table: list[dict[str, str]]) -> list[tuple[str, str]]:
    
    ignore = None
    
    statistics = {}
    
    for record in table:
        name = record['Metric Name']
        data = record['Metric Value']
        level = int(record['Hierarchy Level'])
        if not ignore is None:
            if level > ignore:
                continue
            ignore = None
        if name == 'Efficient-core (E-core)':
            ignore = level
            continue
        if data == '':
            continue
        statistics[name] = data

    name_size = 0
    data_size = 0
    
    for group in TUNE_DISPLAY_METRICS:
        for name, level, kind in group:
            data = statistics[name]
            match kind:
                case 's':
                    data = f'{float(data):.2f}s'
                case 'i':
                    data = f'{int(data):,}'
                case 'd%':
                    data = f'{float(data):.1f}%'
                case 'p%':
                    data = f'{100 * float(data):.1f}%'
            name_size = max(name_size, len(name) + level * 2)
            data_size = max(data_size, len(data))
            statistics[name] = data
    
    buffer: list[str] = []

    for group in TUNE_DISPLAY_METRICS:
        for name, level, _ in group:
            data = statistics[name]
            name = '  ' * level + name
            buffer.append(f'{name.ljust(name_size)}  {data.rjust(data_size)}')
        buffer.append('')

    return '\n'.join(buffer)

def kernel_uarch(version: str):
    
    out_path = get_tune_out_path(f'kernel-{version}')
    
    bin_path = get_rust_exe_path('solve')

    command = [
        'powershell.exe', 
        '-NoProfile', 
        '-ExecutionPolicy', 'Bypass', 
        '-File', KERNEL_UARCH_PS1_PATH, 
        '-Path', bin_path,
        '-Version', version
    ]
        
    tune_uarch(out_path, command)
    
def solver_uarch(name: str):
    
    tick = TICKS[- 1]

    fzn_path = get_zinc_fzn_path(name, tick)
    
    out_path = get_tune_out_path(name)
    
    command = [
        'powershell.exe', 
        '-NoProfile', 
        '-ExecutionPolicy', 'Bypass', 
        '-File', SOLVER_UARCH_PS1_PATH, 
        '-Name', name, 
        '-Path', fzn_path
    ]
        
    tune_uarch(out_path, command)

def kernel_bench(writer, version: str):
    
    bin_path = get_rust_exe_path('solve')
    
    with tqdm.tqdm(total = len(TICKS) * SOLVER_BENCH_COUNT) as progress:
        
        for tick in TICKS:
            
            progress.desc = f'kernel [v:{version} t:{tick}]'

            for _ in range(SOLVER_BENCH_COUNT):
                
                command = [bin_path, '--tick', tick, '--version', version]
                    
                try:
                    process = run(command, timeout = SOLVER_BENCH_TIMEOUT, capture = True)
                except subprocess.TimeoutExpired:
                    return
                
                solve_duration, total_duration, *_ = process.stdout.split(',')
                
                solve_duration = int(solve_duration)
                
                total_duration = int(total_duration)
                
                setup_duration = total_duration - solve_duration
                
                writer.writerow([tick, 'kernel', version, setup_duration, solve_duration, process.peak_memory])
                
                progress.update(1)
            
def solver_bench(writer, name: str):
    
    with tqdm.tqdm(total = len(TICKS) * SOLVER_BENCH_COUNT) as progress:
        
        for tick in TICKS:
            
            progress.desc = f'{name} [v:- t:{tick}]'

            for _ in range(SOLVER_BENCH_COUNT):
                
                try:
                    process = zinc_execute(name, tick, timeout = SOLVER_BENCH_TIMEOUT, capture = True)
                except subprocess.TimeoutExpired:
                    return
                
                output = process.stdout
                
                setup_match = SOLVER_BENCH_SETUP_TIME_PATTERN.search(output)

                if setup_match is None:
                    setup_duration = 0
                else:
                    setup_duration = int(decimal.Decimal(setup_match.group(1)) * 1_000_000_000)
                    
                solve_match = SOLVER_BENCH_SOLVE_TIME_PATTERN.search(output)

                if solve_match is None:
                    solve_duration = 0
                else:
                    solve_duration = int(decimal.Decimal(solve_match.group(1)) * 1_000_000_000)
                
                writer.writerow([tick, name, '-', setup_duration, solve_duration, process.peak_memory])
                
                progress.update(1)
                
KernelSample = collections.namedtuple('KernelSample', ['locates', 'settles', 'negates', 'selects', 'coerces', 'reverts'])

def kernel_bench_contribution_display(means, samples):

    rows = []

    for index in range(3):
        buckets = collections.defaultdict(dict)
        contributions = {}

        for configuration in means:
            version, kind, field, queue, cache, probe = configuration.split('_')
            version = version.lower().removeprefix('v')
            modules = (field, queue, cache)
            module = modules[index]
            fixed = modules[:index] + modules[index + 1:]
            buckets[(version, kind, probe, fixed)][module] = configuration
            contributions.setdefault((kind, module, version), [])

        for (version, kind, _, _), configurations in buckets.items():
            if len(configurations) < 2:
                continue
            
            baseline = min(configurations.values(), key = lambda key: (means[key], key))
            
            reference = samples[baseline.lower()]

            for module, key in configurations.items():
                sample = samples[key.lower()]
                duration = means[key] - means[baseline]
                settles = sample.settles - reference.settles
                negates = sample.negates - reference.negates
                reverts = sample.reverts - reference.reverts
                contributions[(kind, module, version)].append((duration, settles, negates, reverts))

        module_rows = []

        for (kind, module, version), values in contributions.items():
            averages = [statistics.mean(column) for column in zip(*values)] if values else [None] * 4
            module_rows.append([kind, module, version, *averages])

        module_rows.sort(key = lambda row: (row[3] is None, row[3], row[1], row[0], row[2]))
        rows.extend(module_rows)

    for row in rows:
        for column in range(3, 7):
            if row[column] is not None:
                row[column] = f'{round(row[column]):+d}'

    return tabulate.tabulate(
        rows,
        headers = ['type', 'module', 'v', 'mean Δ time', 'mean Δ settles', 'mean Δ negates', 'mean Δ reverts'],
        tablefmt = 'pipe',
        missingval = '-',
        disable_numparse = [3, 4, 5, 6],
        colalign = ['left'] * 3 + ['right'] * 4
    )

def kernel_bench_display():

    samples = {}
    
    with open(KERNEL_BENCH_STATISTICS_CSV_PATH, 'r', encoding = 'utf-8-sig', newline = '') as file:
        for name, _, locates, settles, negates, selects, coerces, reverts, _ in csv.reader(file):
            samples[name.lower()] = KernelSample(int(locates), int(settles), int(negates), int(selects), int(coerces), int(reverts))

    records = collections.defaultdict(list)
    with open(KERNEL_BENCH_CSV_PATH, 'r', newline = '') as file:
        for (name, duration) in csv.reader(file):
            records[name].append(int(duration))
            
    means = {}
    rows = []
    for configuration, durations in records.items():
        version, type, name = configuration.split('_', 2)
        version = version.lower().removeprefix('v')
        modules = (part.ljust(3, ' ') for part in name.split('_') if not part.startswith('P'))
        name = ' '.join(modules)
        mean = statistics.mean(durations)
        stdv = statistics.stdev(durations)
        stdv = stdv / mean * 100
        mean = mean / 1_000_000
        means[configuration] = mean
        rows.append([type, name, version, mean, stdv, *samples[configuration.lower()][1:]])
        
    rows = sorted(rows, key = lambda row: (row[3], row[4]))

    tabrows = []
        
    for row in rows:
        row = copy.deepcopy(row)
        for col in [0, 1, 2]:
            row[col] = f'`{row[col]}`'
        tabrows.append(row)
        
    text = tabulate.tabulate(
        tabrows, 
        headers = ['type', 'name', 'v', 'solve mean', 'solve stdv', 'settles', 'negates', 'selects', 'coerces', 'reverts'], 
        tablefmt = 'pipe', 
        floatfmt = '.0f',
        colalign = ['left'] * 3 + ['right'] * 7
    )
    
    contribution_text = kernel_bench_contribution_display(means, samples)
    
    return (rows, text, contribution_text)

def relative_stdv(values, mean):
    
    if len(values) < 2:
        return None
    
    return statistics.stdev(values) / mean * 100 if mean else 0

def solver_bench_display():

    records = collections.defaultdict(list)
    with open(SOLVER_BENCH_CSV_PATH, 'r', newline = '') as file:
        for tick, name, version, setup_duration, solve_duration, *memory in csv.reader(file):
            peak_memory = int(memory[0]) if memory and memory[0].strip() else None
            records[(int(tick), name, version)].append((int(setup_duration), int(solve_duration), peak_memory))
            
    rows = []
    for (tick, name, version), durations in records.items():
        setup_durations, solve_durations, peak_memories = zip(*durations)
        setup_mean = statistics.mean(setup_durations)
        setup_stdv = relative_stdv(setup_durations, setup_mean)
        solve_mean = statistics.mean(solve_durations)
        solve_stdv = relative_stdv(solve_durations, solve_mean)
        setup_mean = setup_mean / 1_000_000
        solve_mean = solve_mean / 1_000_000
        memories = [memory / 1_048_576 for memory in peak_memories if memory is not None]
        memory_mean = statistics.mean(memories) if memories else None
        memory_stdv = relative_stdv(memories, memory_mean)
        rows.append([tick, name, version, setup_mean, setup_stdv, solve_mean, solve_stdv, memory_mean, memory_stdv])
        
    rows = sorted(rows, key = lambda row: (- row[0], row[3] + row[5], row[6] or 0, row[4] or 0))
    
    tabrows = []
    
    for row in rows:
        row = copy.deepcopy(row)
        for col in [0, 1, 2]:
            row[col] = f'`{row[col]}`'
        tabrows.append(row)
    
    text = tabulate.tabulate(
        tabrows, 
        headers = ['tick', 'name', 'v', 'setup mean', 'setup stdv', 'solve mean', 'solve stdv', 'memory mean', 'memory stdv'],
        missingval = '-', 
        tablefmt = 'pipe', 
        floatfmt = '.0f',
        colalign = ['left', 'left', 'left', 'right', 'right', 'right', 'right', 'right', 'right']
    )
    
    return (rows, text)

def solver_bench_plot():
    
    records = collections.defaultdict(list)

    with open(SOLVER_BENCH_CSV_PATH, 'r', newline = '') as file:
        for tick, name, version, setup_duration, solve_duration, *_ in csv.reader(file):
            total_duration = int(setup_duration) + int(solve_duration)
            records[(name, version, int(tick))].append(total_duration)

    series = collections.defaultdict(dict)

    for (name, version, tick), durations in records.items():
        total_mean = statistics.mean(durations) / 1_000_000
        series[(name, version)][tick] = total_mean

    last_tick = max(tick for tick_values in series.values() for tick in tick_values)
    last_tick_values = [tick_values[last_tick] for tick_values in series.values() if last_tick in tick_values]
    last_tick_average = statistics.mean(last_tick_values)

    values_below_average = [value for tick_values in series.values() for value in tick_values.values() if value < last_tick_average]
    max_below_average = max(values_below_average)

    first_tick_values = [tick_values[1] for tick_values in series.values() if 1 in tick_values]
    max_first_tick = max(first_tick_values)

    y_max = max_below_average + max_first_tick

    fig, ax = plt.subplots(figsize = (12, 7))

    for (name, version), tick_values in sorted(series.items()):
        ticks = sorted(tick_values)
        means = [tick_values[tick] for tick in ticks]
        ax.plot(ticks, means, marker = 'o', label = f'{name} ({version})')

    ax.set_title('Average Total Solver Time by Tick')
    ax.set_xlabel('Tick')
    ax.set_ylabel('Average setup + solve time (ms)')
    ax.set_xticks(range(1, 11))
    ax.set_ylim(0, y_max)
    ax.grid(True, alpha = 0.3)
    ax.legend(title = 'Solver', bbox_to_anchor = (1.02, 1), loc = 'upper left')

    fig.tight_layout()
    
    path = get_data_path(f'solver-bench-plot.svg')
    
    fig.savefig(path, format = 'svg', bbox_inches = 'tight')
    
    return path

def main_perform():
    
    for name in ['stage', 'solve']:
        rust_compile(name)
    
    for name in SOLVERS:
        for tick in TICKS:
            zinc_compile(name, tick)
    
    if os.path.exists(SOLVER_BENCH_CSV_PATH):
            os.remove(SOLVER_BENCH_CSV_PATH)
        
    with open(SOLVER_BENCH_CSV_PATH, 'a', newline = '') as file:

        writer = csv.writer(file)

        for version in KERNEL_SOLVE_VERSIONS:
            kernel_bench(writer, version)
        
        for name in SOLVERS:
            solver_bench(writer, name)
    
    for version in KERNEL_SOLVE_VERSIONS:
        kernel_uarch(version)
    
    for name in SOLVERS:
        solver_uarch(name)

def main_display():
    
    kernel_bench_csv_path = KERNEL_BENCH_CSV_PATH
    
    solver_bench_csv_path = SOLVER_BENCH_CSV_PATH
    
    kernel_bench_rows, kernel_bench_text, kernel_bench_contribution_text = kernel_bench_display()
        
    solver_bench_rows, solver_bench_text = solver_bench_display()
    
    fast_key = lambda row: (row[3], row[4])

    fast_scalar_A_row = min((row for row in kernel_bench_rows if row[0] == 'scalar'), key = fast_key)
    fast_object_X_row = min((row for row in kernel_bench_rows if row[0] == 'object' and 'X' in row[1]), key = fast_key)
    fast_object_R_row = min((row for row in kernel_bench_rows if row[0] == 'object' and 'R' in row[1]), key = fast_key)
    
    fast_scalar_A_v = fast_scalar_A_row[2]
    fast_scalar_A_name = fast_scalar_A_row[1]
    fast_scalar_A_time = round(fast_scalar_A_row[3])
    
    fast_object_X_v = fast_object_X_row[2]
    fast_object_X_name = fast_object_X_row[1]
    fast_object_X_time = round( fast_object_X_row[3])
    
    fast_object_R_v = fast_object_R_row[2]
    fast_object_R_name = fast_object_R_row[1]
    fast_object_R_time = round( fast_object_R_row[3])

    solver_bench_svg_path = solver_bench_plot()
    
    tune_display_names = []
    
    for version in KERNEL_SOLVE_VERSIONS:
        tune_display_names.append(f'kernel-{version}')
        
    for name in SOLVERS:
        tune_display_names.append(name)

    tune_display_texts = []
    
    for name in tune_display_names:
        text = tune_display(tune_export(name))
        tune_display_texts.append(f'### {name}\n\n```\n{text}\n```')
        
    tune_display_text = '\n\n'.join(tune_display_texts)

    with open(BASE_TEMPLATE_PATH, mode = 'r', encoding = 'utf-8') as file:
        base_template = file.read()
        
    with open(ROOT_TEMPLATE_PATH, mode = 'r', encoding = 'utf-8') as file:
        root_template = file.read()
    
    text = root_template.format(
        fast_scalar_A_v = fast_scalar_A_v,
        fast_scalar_A_name = fast_scalar_A_name,
        fast_scalar_A_time = fast_scalar_A_time,
        fast_object_X_v = fast_object_X_v,
        fast_object_X_name = fast_object_X_name,
        fast_object_X_time = fast_object_X_time,
        fast_object_R_v = fast_object_R_v,
        fast_object_R_name = fast_object_R_name,
        fast_object_R_time = fast_object_R_time,
        kernel_bench_csv_path = get_url_path(kernel_bench_csv_path),
        solver_bench_mzn_path = get_url_path(ZINC_MZN_PATH),
        solver_bench_csv_path = get_url_path(solver_bench_csv_path),
        solver_bench_svg_path = get_url_path(solver_bench_svg_path),
        solver_bench_text = solver_bench_text,
        kernel_bench_text = kernel_bench_text,
        kernel_bench_contribution_text = kernel_bench_contribution_text,
        tune_display_text = tune_display_text
    )
    
    text = base_template.format(
        process_text = text
    )
    
    with open(BASE_README_PATH, mode = 'w', encoding = 'utf-8') as file:
        file.write(text)
    
if __name__ == '__main__':
    main_perform()
    main_display()
