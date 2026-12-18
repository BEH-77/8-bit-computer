"""Regenerate all nine circuits in temporary directories; never replace sources."""
from pathlib import Path
import tempfile
from build_multipliers import generate as multiplication
from build_dividers import generate as division
from build_shared import generate as shared
from arithmetic_circuit import ROOT

with tempfile.TemporaryDirectory(prefix='sap1-regeneration-') as tmp:
    destination = Path(tmp)
    multiplication(destination / 'multiplication')
    division(destination / 'division')
    shared(destination / 'final/sap1-mul-div.circ')
    for group in ('multiplication', 'division', 'final'):
        for generated in sorted((destination / group).glob('*.circ')):
            existing = next((ROOT / 'simulations' / group).rglob(generated.name))
            if generated.read_bytes() != existing.read_bytes():
                raise SystemExit(f'NOT REPRODUCIBLE: {existing}')
            print(f'Byte-identical: {existing.relative_to(ROOT)}')
