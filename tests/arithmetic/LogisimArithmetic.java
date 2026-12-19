import com.cburch.logisim.Main;
import com.cburch.logisim.circuit.Circuit;
import com.cburch.logisim.circuit.CircuitState;
import com.cburch.logisim.data.Value;
import com.cburch.logisim.file.Loader;
import com.cburch.logisim.file.LogisimFile;
import com.cburch.logisim.instance.Instance;
import com.cburch.logisim.instance.StdAttr;
import com.cburch.logisim.proj.Project;
import com.cburch.logisim.std.wiring.Pin;
import java.io.File;
import java.io.PrintWriter;
import java.util.HashMap;
import java.util.Map;

/** Drives input pins and explicitly settles the real Logisim engine after each transition. */
public class LogisimArithmetic {
    static final int[][] MULTIPLICATION = {
        {0,0},{0,1},{0,255},{1,0},{1,1},{1,255},{2,128},{3,7},{6,4},{13,11},
        {15,15},{16,16},{25,10},{50,50},{64,64},{100,100},{127,127},{128,128},
        {170,85},{200,200},{254,255},{255,255}
    };
    static final int[][] DIVISION = {
        {0,1},{0,255},{1,1},{1,2},{5,10},{10,2},{23,5},{100,3},{127,7},{128,2},
        {128,128},{200,15},{254,255},{255,1},{255,2},{255,3},{255,127},
        {255,128},{255,254},{255,255},{0,0},{1,0},{128,0},{255,0}
    };
    static final int LDA = 0x00, ADD = 0x10, SUB = 0x20, MUL = 0x30,
        DIV = 0x40, OUT = 0xe0, HLT = 0xf0;
    static final String HEADER = "algorithm,a,b,low,high,div_zero,fetch,operand,init,iterations,correction,write_back,total";
    static boolean debug;

    static class Simulation {
        final Circuit circuit;
        final CircuitState state;
        final Map<String, Instance> pins = new HashMap<>();

        Simulation(Project project, Circuit circuit) {
            this.circuit = circuit;
            state = CircuitState.createRootState(project, circuit, Thread.currentThread());
            for (var component : circuit.getNonWires()) {
                if (component.getFactory() instanceof Pin) {
                    var pin = Instance.getInstanceFor(component);
                    pins.put(pin.getAttributeValue(StdAttr.LABEL), pin);
                }
            }
            settle();
        }

        void set(String name, int value) {
            var pin = pins.get(name);
            Pin.FACTORY.driveInputPin(state.getInstanceState(pin),
                Value.createKnown(Pin.FACTORY.getWidth(pin), value));
            state.markComponentAsDirty(pin.getComponent());
        }

        int get(String name) {
            var value = state.getValue(pins.get(name).getLocation());
            if (!value.isFullyDefined()) {
                throw new AssertionError(circuit.getName() + " pin " + name + " is " + value);
            }
            return (int) value.toLongValue();
        }

        void settle() {
            state.getPropagator().propagate();
            require(!state.getPropagator().isOscillating(), "oscillation in " + circuit.getName());
        }

        void edge() {
            set("CLK", 1);
            settle();
            if (debug) {
                var out = new StringBuilder(circuit.getName());
                for (String signal : new String[]{"PHASE","PC","MAR","IR","DRIVERS","W_BUS",
                    "A","B","START","BUSY","DONE","STEP","COMMIT","LOW","HIGH"}) {
                    if (pins.containsKey(signal)) {
                        out.append(' ').append(signal).append('=')
                           .append(state.getValue(pins.get(signal).getLocation()));
                    }
                }
                System.err.println(out);
            }
            set("CLK", 0);
            settle();
        }

        void reset() {
            set("CLK", 0);
            set("RESET", 1);
            settle();
            edge();
            set("RESET", 0);
            settle();
        }

        void equal(String pin, int expected) {
            int actual = get(pin);
            if (actual != expected) {
                throw new AssertionError(circuit.getName() + " " + pin
                    + " expected " + expected + ", observed " + actual);
            }
        }
    }

    record Result(int low, int high, int error, int iterations, int correction) {
        int arithmetic() {
            return iterations + correction;
        }

        String row(String algorithm, int a, int b) {
            return "%s,%d,%d,%d,%d,%d,3,2,1,%d,%d,1,%d".formatted(
                algorithm, a, b, low, high, error, iterations, correction, arithmetic() + 7);
        }
    }

    static Result expected(String id, int a, int b) {
        boolean division = id.startsWith("D");
        if (division && b == 0) {
            return new Result(a, 0, 1, 0, 0);
        }
        int result = a * b;
        int iterations = switch (id) {
            case "M1" -> a;
            case "M2", "D2", "D3" -> 8;
            case "M3", "D4" -> 4;
            case "M4" -> 1;
            case "D1" -> a / b + 1;
            default -> throw new IllegalArgumentException(id);
        };
        // In non-restoring division the last quotient bit is the final sign test.
        int correction = id.equals("D3") && (a / b & 1) == 0 ? 1 : 0;
        return new Result(division ? a / b : result & 255, division ? a % b : result >> 8,
            0, iterations, correction);
    }

    static Result unit(Simulation s, String id, int a, int b) {
        if (s.pins.containsKey("DIVISION")) s.set("DIVISION", id.startsWith("D") ? 1 : 0);
        s.set("A", a);
        s.set("B", b);
        s.set("START", 1);
        s.settle();
        s.edge();
        s.set("START", 0);
        s.settle();
        int steps = 0, correction = 0;
        while (s.get("DONE") == 0) {
            s.equal("BUSY", 1);
            if (s.pins.containsKey("DIVISION") && id.startsWith("D")) {
                int trial = 2 * s.get("HIGH") + (s.get("LOW") >> 7);
                require(trial <= 255, "Reachable eight-bit DIV trial overflow");
            }
            int step = s.get("STEP");
            int adjust = s.get("CORRECT");
            require(step + adjust == 1, "Unclassified arithmetic edge");
            steps += step;
            correction += adjust;
            require(steps + correction <= 256, "Unit did not terminate");
            s.edge();
        }
        s.equal("BUSY", 0);
        s.equal("ITERATIONS", steps);
        s.equal("ARITH_CYCLES", steps + correction);
        var observed = new Result(s.get("LOW"), s.get("HIGH"), s.get("ERROR_ZERO"), steps, correction);
        var oracle = expected(id, a, b);
        if (!oracle.equals(observed)) {
            throw new AssertionError(id + " (" + a + "," + b + ") expected "
                + oracle + ", observed " + observed);
        }
        if (id.startsWith("D") && b != 0) {
            require(b * observed.low + observed.high == a && observed.high < b,
                "Euclidean division identity failed");
        }
        s.edge();
        s.equal("DONE", 0);
        s.equal("BUSY", 0);
        return observed;
    }

    static void upload(Simulation s, int... memory) {
        s.reset();
        s.set("PROGRAM", 1);
        s.set("WRITE", 1);
        for (int address = 0; address < 16; address++) {
            s.set("ADDRESS", address);
            s.set("DATA", address < memory.length ? memory[address] : 0);
            s.settle();
            s.edge();
        }
        s.equal("PC", 0);
        s.set("WRITE", 0);
        s.set("PROGRAM", 0);
        s.settle();
        s.reset();
    }

    static void bus(Simulation s) {
        int drivers = s.get("DRIVERS");
        require(Integer.bitCount(drivers) <= 1, "Concurrent W-Bus sources: " + drivers);
        if (drivers != 0) {
            s.get("W_BUS");
        }
    }

    static void legacy(Simulation s) {
        // Carry, borrow, OUT hold, signed conversion, HLT, and both operand sources.
        upload(s, LDA|12, ADD|13, OUT, SUB|14, OUT, LDA|15, OUT, HLT,
            0,0,0,0,255,2,2,128);
        int seen = 0;
        int[] outputs = {1, 255, 128};
        for (int edge = 0; edge < 70 && s.get("HALTED") == 0; edge++) {
            bus(s);
            boolean output = s.get("DRIVERS") == 4;
            s.edge();
            if (output) {
                int signed = (byte) outputs[seen];
                int magnitude = Math.abs(signed);
                s.equal("OUT_BYTE", outputs[seen++]);
                s.equal("MINUS", signed < 0 ? 1 : 0);
                s.equal("HUNDREDS", magnitude / 100);
                s.equal("TENS", magnitude / 10 % 10);
                s.equal("UNITS", magnitude % 10);
            } else if (seen > 0) {
                s.equal("OUT_BYTE", outputs[seen - 1]);
            }
        }
        require(seen == 3, "OUT did not run three times");
        s.equal("HALTED", 1);
        s.equal("PC", 8);
        s.edge();
        s.equal("PC", 8);
        s.equal("HALTED", 1);
        // The built-in oscillator must execute the same transfers as single step.
        upload(s, LDA|3, OUT, HLT, 42);
        s.set("AUTO", 1);
        s.settle();
        for (int half = 0; half < 64 && s.get("HALTED") == 0; half++) {
            bus(s);
            s.state.getPropagator().toggleClocks();
            s.settle();
        }
        s.equal("HALTED", 1);
        s.equal("OUT_BYTE", 42);
        s.set("AUTO", 0);
        s.settle();
        // Reserved opcode is harmless and the 4-bit PC wraps from 15 to 0.
        int[] reserved = new int[16];
        java.util.Arrays.fill(reserved, 0x50);
        upload(s, reserved);
        for (int i = 0; i < 96; i++) {
            bus(s);
            s.edge();
        }
        s.equal("PC", 0);
        s.equal("A", 0);
        s.equal("R", 0);
    }

    static void toPhase(Simulation s, int phase, int address) {
        for (int n = 0; n < 300; n++) {
            if (s.get("PHASE") == phase && s.get("PC") == address) {
                return;
            }
            bus(s);
            s.edge();
        }
        throw new AssertionError("Cannot reach phase " + phase + " with PC " + address);
    }

    static Result instruction(Simulation s, String id, int address, int a, int b, int previousHigh) {
        var oracle = expected(id, a, b);
        int fetch = 0, operand = 0, init = 0, iter = 0, correction = 0, write = 0;
        int previousOut = s.get("OUT_BYTE");
        int previousError = s.get("DIV_ZERO");
        do {
            bus(s);
            int phase = s.get("PHASE");
            switch (phase) {
                case 0, 1, 2, 4 -> fetch++;
                case 8, 16 -> operand++;
                case 32 -> {
                    s.equal("PC", (address + 1) & 15);
                    s.equal("A", a);
                    s.equal("B", b);
                    s.equal("R", previousHigh);
                    s.equal("OUT_BYTE", previousOut);
                    if (s.get("START") == 1) {
                        init++;
                    } else if (s.get("DONE") == 1) {
                        s.equal("COMMIT", 1);
                        s.equal("BUSY", 0);
                        write++;
                    } else {
                        s.equal("BUSY", 1);
                        int step = s.get("STEP"), fix = s.get("CORRECT");
                        require(step + fix == 1, "Unclassified work");
                        iter += step;
                        correction += fix;
                    }
                }
                default -> throw new AssertionError("Ring lost one-hot state " + phase);
            }
            require(fetch + operand + init + iter + correction + write <= 264,
                "Instruction did not retire");
            s.edge();
        } while (write == 0);
        require(fetch == 3 && operand == 2 && init == 1 && write == 1, "Wrong instruction phases");
        s.equal("PHASE", 1);
        s.equal("PC", (address + 1) & 15);
        s.equal("A", oracle.error == 0 ? oracle.low : a);
        s.equal("B", b);
        s.equal("R", oracle.error == 0 ? oracle.high : previousHigh);
        s.equal("OUT_BYTE", previousOut);
        s.equal("DIV_ZERO", id.startsWith("D") ? oracle.error : previousError);
        s.equal("BUSY", 0);
        s.equal("DONE", 0);
        s.equal("ITERATIONS", iter);
        s.equal("ARITH_CYCLES", iter + correction);
        var observed = new Result(s.get("A"), s.get("R"), s.get("DIV_ZERO"), iter, correction);
        require(iter == oracle.iterations && correction == oracle.correction,
            "Wrong number of work edges in " + id + " (" + a + "," + b + "): " + observed);
        return observed;
    }

    static int[] program(int op, int a, int b, int next) {
        return new int[]{LDA|14, op|15, next, OUT, HLT, 0,0,0,0,0,0,0,0,0,a,b};
    }

    static void integrated(Simulation s, String id, int[][] pairs, PrintWriter rows) {
        boolean division = id.startsWith("D");
        int opcode = division ? DIV : MUL;
        legacy(s);
        for (int[] pair : pairs) {
            int a = pair[0], b = pair[1];
            upload(s, program(opcode, a, b, OUT));
            toPhase(s, 1, 1);
            Result measured = instruction(s, id, 1, a, b, 0);
            rows.println(measured.row(id, a, b));
            toPhase(s, 8, 5);
            s.equal("OUT_BYTE", measured.low);
            s.equal("HALTED", 1);
        }

        // Consecutive extended instructions followed by OUT and HLT.
        upload(s, program(opcode, 255, 3, opcode|15));
        toPhase(s, 1, 1);
        var first = instruction(s, id, 1, 255, 3, 0);
        var second = instruction(s, id, 2, first.low, 3, first.high);
        toPhase(s, 8, 5);
        s.equal("OUT_BYTE", second.low);
        s.equal("HALTED", 1);

        // Reset after START while busy, then run the same program from address zero.
        upload(s, program(opcode, 255, 3, OUT));
        toPhase(s, 32, 2);
        s.edge();
        s.equal("BUSY", 1);
        s.reset();
        s.equal("BUSY", 0);
        s.equal("DONE", 0);
        s.equal("A", 0);
        s.equal("B", 0);
        s.equal("R", 0);
        s.equal("PC", 0);
        s.equal("ARITH_CYCLES", 0);
        toPhase(s, 1, 1);
        instruction(s, id, 1, 255, 3, 0);
        s.reset();
        s.equal("PC", 0);
        s.equal("R", 0);
        s.equal("DIV_ZERO", 0);

        if (division) {
            // MUL leaves a nonzero R, then zero-divisor DIV must preserve it and A.
            upload(s, LDA|13, MUL|14, DIV|15, MUL|14, DIV|14, OUT, HLT,0,0,0,0,0,0,255,3,0);
            toPhase(s, 1, 1);
            var product = instruction(s, "M2", 1, 255, 3, 0);
            var error = instruction(s, id, 2, product.low, 0, product.high);
            var preserved = instruction(s, "M2", 3, error.low, 3, error.high);
            s.equal("DIV_ZERO", 1);
            instruction(s, id, 4, preserved.low, 3, preserved.high);
            toPhase(s, 8, 7);
            s.equal("HALTED", 1);
        }
    }

    /** Compare a complete program at each retirement, including held registers. */
    static int checkProgram(Simulation s, String id, int[] memory, boolean automatic) {
        upload(s, memory);
        int a = 0, b = 0, r = 0, out = 0, error = 0, pc = 0;
        if (automatic) { s.set("AUTO", 1); s.settle(); }
        int half = 0, cycles = 0;
        for (int instructions = 0; instructions < 16; instructions++) {
            int code = memory[pc], op = code >> 4, operand = memory[code & 15];
            int nextPC = (pc + 1) & 15;
            if (op == 15) {
                for (int n = 0; n < 10 && s.get("HALTED") == 0; n++) {
                    bus(s);
                    if (automatic) { s.state.getPropagator().toggleClocks(); s.settle(); }
                    else { s.edge(); cycles++; }
                }
                s.equal("HALTED", 1); s.equal("PC", nextPC);
                s.equal("A", a); s.equal("B", b); s.equal("R", r);
                s.equal("OUT_BYTE", out); s.equal("DIV_ZERO", error);
                s.set("AUTO", 0); s.settle(); return cycles;
            }
            switch (op) {
                case 0 -> a = operand;
                case 1 -> { b = operand; a = (a + b) & 255; }
                case 2 -> { b = operand; a = (a - b) & 255; }
                case 3 -> { b = operand; int product = a * b; a = product & 255; r = product >> 8; }
                case 4 -> { b = operand; if (b == 0) error = 1;
                            else { r = a % b; a /= b; error = 0; } }
                case 14 -> out = a;
                default -> { }
            }
            boolean retired = false;
            for (int n = 0; n < 600; n++) {
                bus(s);
                if (automatic) { s.state.getPropagator().toggleClocks(); s.settle(); half++; }
                else { s.edge(); cycles++; }
                if (s.get("PHASE") == 1 && s.get("PC") == nextPC) { retired = true; break; }
            }
            require(retired, "Program instruction did not terminate: " + code);
            s.equal("A", a); s.equal("B", b); s.equal("R", r);
            s.equal("OUT_BYTE", out); s.equal("DIV_ZERO", error);
            pc = nextPC;
        }
        throw new AssertionError("Program did not halt");
    }

    static void expanded(Simulation s, String id) {
        boolean division = id.startsWith("D") || s.circuit.getNonWires().stream()
            .anyMatch(c -> c.getFactory().getName().equals("Shared_MUL_DIV"));
        int arithmetic = id.startsWith("D") ? DIV : MUL;
        checkProgram(s, id, new int[]{LDA|12,arithmetic|13,ADD|14,SUB|15,OUT,HLT,
            0,0,0,0,0,0,255,3,7,2}, true);
        if (division) {
            checkProgram(s, id, new int[]{LDA|12,MUL|13,DIV|15,MUL|13,DIV|14,ADD|13,SUB|14,OUT,HLT,
                0,0,0,255,3,2,0}, true);
        }
        java.util.Random rng = new java.util.Random(2305);
        for (int test = 0; test < 128; test++) {
            int[] memory = new int[16];
            memory[0] = LDA|12; memory[9] = OUT; memory[10] = HLT;
            for (int i = 12; i < 16; i++) memory[i] = rng.nextInt(256);
            if ((test & 3) == 0) memory[15] = 0;
            int[] ops = division ? new int[]{LDA,ADD,SUB,MUL,DIV,OUT,0x50}
                                 : new int[]{LDA,ADD,SUB,MUL,OUT,0x50};
            for (int i = 1; i < 9; i++) memory[i] = ops[rng.nextInt(ops.length)] | (12+rng.nextInt(4));
            checkProgram(s, id, memory, test < 8);
        }
        // Reset at every edge through fetch, load, initialization, work, and retirement.
        int span = expected(id, 255, 2).arithmetic() + 8;
        for (int offset = 0; offset < span; offset++) {
            upload(s, program(arithmetic, 255, 2, OUT));
            toPhase(s, 1, 1);
            for (int n = 0; n < offset; n++) { bus(s); s.edge(); }
            s.reset();
            for (String pin : new String[]{"A","B","R","PC","OUT_BYTE","BUSY","DONE","DIV_ZERO","ARITH_CYCLES"}) s.equal(pin, 0);
        }
        if (id.equals("D3")) {
            upload(s, program(DIV, 128, 2, OUT));
            int n = 0;
            while (s.get("CORRECT") == 0 && n++ < 60) s.edge();
            s.equal("CORRECT", 1); s.reset();
            s.equal("CORRECT", 0); s.equal("BUSY", 0); s.equal("A", 0);
        }
    }

    static void demonstrations(Project project, File source, File results, String id) throws Exception {
        File root = source.getAbsoluteFile().getParentFile();
        while (root != null && !new File(root, "programs").isDirectory()) root = root.getParentFile();
        require(root != null, "Cannot locate programs directory");
        boolean division = id.startsWith("D") || source.getName().equals("sap1-mul-div.circ");
        try (var csv = new PrintWriter(new File(results, id + "-demonstrations.csv"))) {
            csv.println("program,active_edges_to_halt,a,b,r,out,div_zero");
            for (String name : new String[]{"multiply","multiply-high","divide","divide-zero","mixed","shared"}) {
                if (!division && !name.startsWith("multiply")) continue;
                String content = java.nio.file.Files.readString(new File(root, "programs/"+name+".hex").toPath());
                String[] words = content.substring(content.indexOf('\n')).trim().split("\\s+");
                int[] memory = new int[16];
                for (int i=0; i<words.length; i++) memory[i] = Integer.parseInt(words[i],16);
                var cpu = new Simulation(project, project.getLogisimFile().getMainCircuit());
                int edges = checkProgram(cpu, id, memory, false);
                csv.printf("%s,%d,%d,%d,%d,%d,%d%n", name,edges,cpu.get("A"),cpu.get("B"),cpu.get("R"),cpu.get("OUT_BYTE"),cpu.get("DIV_ZERO"));
            }
        }
    }

    static void trace(Simulation s, String id, File results) throws Exception {
        s.reset();
        if (s.pins.containsKey("DIVISION")) s.set("DIVISION", id.startsWith("D")?1:0);
        s.set("A", id.startsWith("D")?23:13); s.set("B", id.startsWith("D")?5:11);
        s.set("START",1); s.settle(); s.edge(); s.set("START",0); s.settle();
        try (var csv = new PrintWriter(new File(results, id+"-trace.csv"))) {
            csv.println("edge,low,high,busy,done,iterations,arithmetic_cycles");
            for(int n=0;n<=256;n++) {
                csv.printf("%d,%d,%d,%d,%d,%d,%d%n", n,s.get("LOW"),s.get("HIGH"),s.get("BUSY"),s.get("DONE"),s.get("ITERATIONS"),s.get("ARITH_CYCLES"));
                if(s.get("DONE")==1) break;
                s.edge();
            }
        }
        s.reset();
    }

    static void require(boolean condition, String error) {
        if (!condition) {
            throw new AssertionError(error);
        }
    }

    static void run(String[] args) throws Exception {
        String id = args[0];
        File source = new File(args[1]);
        File results = new File(args[2]);
        boolean cpuExhaustive = args.length > 3 && args[3].equals("--cpu-exhaustive");
        boolean exhaustive = cpuExhaustive || args.length > 3 && args[3].equals("--exhaustive");
        debug = args.length > 3 && args[3].equals("--trace");
        int[][] pairs = id.startsWith("D") ? DIVISION : MULTIPLICATION;
        LogisimFile file = new Loader(null).openLogisimFile(source);
        for (Circuit circuit : file.getCircuits()) {
            var conflicts = circuit.getWidthIncompatibilityData();
            require(conflicts == null || conflicts.isEmpty(),
                "Width conflicts in " + circuit.getName() + ": " + circuit.getWidthIncompatibilityData());
        }
        var project = new Project(file);
        var unit = new Simulation(project, file.getCircuit("Arithmetic_Bench"));
        unit.reset();
        trace(unit, id, results);
        demonstrations(project, source, results, id);
        try (var rows = new PrintWriter(new File(results, id + "-instructions.csv"))) {
            rows.println(HEADER);
            for (int[] pair : pairs) {
                unit(unit, id, pair[0], pair[1]);
            }
            for (int[] pair : pairs) {
                if (debug) {
                    break;
                }
                require(expected(id, pair[0], pair[1]).arithmetic() <= 256, "Oracle range");
            }
            integrated(new Simulation(project, file.getMainCircuit()), id, pairs, rows);
        }
        expanded(new Simulation(project, file.getMainCircuit()), id);
        boolean sample = args.length > 3 && args[3].equals("--sample");
        if (exhaustive || sample) {
            int firstA = args.length > 4 ? Integer.parseInt(args[4]) : 0;
            int endA = args.length > 5 ? Integer.parseInt(args[5]) : 256;
            require(firstA >= 0 && firstA < endA && endA <= 256, "Invalid A range");
            int valuesPerA = sample ? 8 : 256;
            var cpuSweep = cpuExhaustive ? new Simulation(project, file.getMainCircuit()) : null;
            long total = 0;
            int min = 256, max = 0, corrections = 0;
            try (var csv = new PrintWriter(new File(results, id + "-distribution.csv"))) {
                csv.println("iterations,correction,count");
                int[][] counts = new int[257][2];
                for (int a = firstA; a < endA; a++) {
                    for (int index = 0; index < valuesPerA; index++) {
                        int b = sample ? (a * 73 + index * 31) & 255 : index;
                        var observed = unit(unit, id, a, b);
                        if (cpuSweep != null) {
                            upload(cpuSweep, program(id.startsWith("D") ? DIV : MUL, a, b, OUT));
                            toPhase(cpuSweep, 1, 1);
                            instruction(cpuSweep, id, 1, a, b, 0);
                        }
                        int edges = observed.arithmetic();
                        total += edges;
                        min = Math.min(min, edges);
                        max = Math.max(max, edges);
                        corrections += observed.correction;
                        counts[observed.iterations][observed.correction]++;
                    }
                }
                for (int i = 0; i <= 256; i++) {
                    for (int j = 0; j <= 1; j++) {
                        if (counts[i][j] != 0) {
                            csv.printf("%d,%d,%d%n", i, j, counts[i][j]);
                        }
                    }
                }
            }
            int pairsTested = (endA - firstA) * valuesPerA;
            if (cpuExhaustive) System.out.printf("%s full CPU sweep passed: %d operand pairs%n", id, pairsTested);
            System.out.printf("%s A=%d..%d: %d pairs, min %d, avg %.8f, max %d, corrections %d%n",
                id, firstA, endA - 1, pairsTested, min, (double) total / pairsTested, max, corrections);
        }
        System.out.printf("%s named cases passed (bench + full CPU): %d; integration regressions and 128 seeded programs passed%n",
            id, pairs.length);
    }

    public static void main(String[] args) {
        Main.headless = true;
        try {
            run(args);
            System.exit(0);
        } catch (Throwable error) {
            error.printStackTrace();
            System.exit(1);
        }
    }
}
