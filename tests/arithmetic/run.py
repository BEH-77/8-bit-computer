#!/usr/bin/env python3
"""Portable Logisim 4.1.0 runner; published evidence requires explicit --results."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('suite', choices=['multiplication', 'division', 'shared', 'all'])
    p.add_argument('--jar', type=Path, default=Path(os.environ.get('LOGISIM_JAR', '/usr/share/java/logisim-evolution/logisim-evolution.jar')))
    p.add_argument('--results', type=Path, default=ROOT / '.results')
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--exhaustive', action='store_true')
    mode.add_argument('--cpu-exhaustive', action='store_true')
    p.add_argument('--first-a', type=int, default=0)
    p.add_argument('--end-a', type=int, default=256)
    args = p.parse_args()
    java, javac = os.environ.get('JAVA', 'java'), os.environ.get('JAVAC', 'javac')
    if not shutil.which(javac) and Path('/usr/lib/jvm/java-21-openjdk/bin/javac').exists():
        javac = '/usr/lib/jvm/java-21-openjdk/bin/javac'
    for command in (java, javac):
        if not shutil.which(command): p.error(f'Missing {command}; install JDK 21 and set JAVA/JAVAC or PATH.')
    if not args.jar.is_file(): p.error('Missing Logisim 4.1.0 JAR; supply --jar or LOGISIM_JAR.')
    version = subprocess.check_output([java, '-jar', str(args.jar), '--version'], text=True, stderr=subprocess.STDOUT)
    if 'Logisim-evolution v4.1.0' not in version: p.error('Only Logisim Evolution 4.1.0 is verified. Refusing another simulator version.')
    print(version, flush=True)
    suites = ['multiplication','division','shared'] if args.suite == 'all' else [args.suite]
    with tempfile.TemporaryDirectory(prefix='sap1-classes-') as temp:
        subprocess.run([javac, '-cp', str(args.jar), '-d', temp, str(ROOT/'tests/arithmetic/LogisimArithmetic.java')], check=True)
        for suite in suites:
            dest = args.results / suite
            dest.mkdir(parents=True, exist_ok=True)
            files = [(f'M{i}', f) for i,f in enumerate(sorted((ROOT/'simulations/multiplication').glob('*/*.circ')),1)] if suite == 'multiplication' else (
                [(f'D{i}',f) for i,f in enumerate(sorted((ROOT/'simulations/division').glob('*/*.circ')),1)] if suite == 'division' else
                [(id,ROOT/'simulations/final/sap1-mul-div.circ') for id in ['M2','D2']])
            for id,file in files:
                command = [java,'-Xmx512m','-Djava.awt.headless=true','-cp',temp+os.pathsep+str(args.jar),'LogisimArithmetic',id,str(file),str(dest)]
                if args.cpu_exhaustive or args.exhaustive:
                    command += ['--cpu-exhaustive' if args.cpu_exhaustive else '--exhaustive',str(args.first_a),str(args.end_a)]
                subprocess.run(command, check=True)
    print(f'Results: {args.results.resolve()}')

if __name__ == '__main__':
    try: main()
    except subprocess.CalledProcessError as error: sys.exit(error.returncode)
