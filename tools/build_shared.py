"""Generate the shared eight-bit ALU / 16-bit MUL and DIV working datapath."""
import argparse
from pathlib import Path
from arithmetic_circuit import Circuit, Project, ROOT
from sap1_arithmetic import (CORE_INPUTS, CORE_OUTPUTS, ALU_INPUTS, ALU_OUTPUTS,
                            BENCH_OUTPUTS, controller, computer, monitor, sap_alu)


def shared(project):
    c = Circuit(project, 'Shared MUL DIV', CORE_INPUTS + (('DIVISION', 1),) + ALU_INPUTS,
                CORE_OUTPUTS + ALU_OUTPUTS)
    mode, busy = c.net('DIVISION', 1), c.net('BUSY', 1)
    q, r = c.net('LOW', 8), c.net('HIGH', 8)
    c.heading('Shared ALU operand  /  right-shift product or left-shift remainder')
    trial = c.join('DIV_TRIAL', c.cut(q, 'DIV_IN_BIT', 7, 1), c.cut(r, 'DIV_R_LOW7', 0, 7))
    c.switch('LEFT', mode, r, trial)
    c.alias(c.net('SUBTRACT', 1), mode)
    c.heading('Multiplication  /  conditional carry-preserving sum and fixed right shift')
    bit = c.cut(q, 'MUL_BIT', 0, 1)
    upper = c.switch('MUL_UPPER', bit, c.join('UNADDED', r, c.const(1)),
                     c.join('ADDED', c.net('SUM', 8), c.net('CARRY', 1)))
    mul_next = c.cut(c.join('MUL_BEFORE_SHIFT', q, upper), 'MUL_NEXT', 1, 16)
    c.heading('Division  /  eight-bit trial; carry is unsigned no-borrow')
    remainder = c.switch('DIV_REMAINDER', c.net('CARRY', 1), trial, c.net('SUM', 8))
    quotient = c.join('DIV_QUOTIENT', c.net('CARRY', 1), c.cut(q, 'DIV_Q_LOW7', 0, 7))
    div_next = c.join('DIV_NEXT', quotient, remainder)
    target = c.switch('NEXT_WORK', mode, mul_next, div_next)
    c.heading('Shared sequencer  /  eight work edges; zero divisor exits on initialization')
    zero = c.gate('AND', 'ERROR_ZERO', mode, c.zero('B_ZERO', c.net('B', 8)))
    count = c.net('COUNT', 3)
    init = controller(c, c.equals('LAST', count, 7), early=zero)
    c.register('COUNT', c.adder('COUNT_INC', count, c.const(3, 1)), busy,
               reset=c.gate('OR', 'COUNT_RESET', init, c.net('RESET', 1)))
    initial = c.join('INITIAL_WORK', c.net('A', 8), c.const(8))
    work = c.register('WORK', c.switch('WORK_D', init, target, initial),
                      c.gate('OR', 'UPDATE', init, busy))
    c.cut(work, 'LOW', 0, 8)
    c.cut(work, 'HIGH', 8, 8)
    c.finish()
    return c


def generate(destination):
    project = Project()
    unit = shared(project)
    alu, measures = sap_alu(project), monitor(project)
    c = Circuit(project, 'Arithmetic Bench', CORE_INPUTS + (('DIVISION', 1),),
                CORE_OUTPUTS + BENCH_OUTPUTS, caption='Shared arithmetic bench / DIVISION: 0=MUL, 1=DIV')
    c.heading('Hold DIVISION and operands steady from START through DONE')
    c.instance(alu, c.interface(alu))
    c.instance(unit, c.interface(unit))
    c.instance(measures, c.interface(measures))
    computer(project, unit, alu, measures, division=unit, shared=True)
    project.save(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'simulations/final/sap1-mul-div.circ')
    generate(parser.parse_args().output)
