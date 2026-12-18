import com.cburch.logisim.Main;
import com.cburch.logisim.file.Loader;
import com.cburch.logisim.proj.Project;
import java.io.File;

/** Export a post-edge register trace using the same Logisim fixture as the tests. */
public class Trace {
    public static void main(String[] args) throws Exception {
        Main.headless = true;
        var file = new Loader(null).openLogisimFile(new File(args[0]));
        var s = new LogisimArithmetic.Simulation(new Project(file), file.getCircuit("Arithmetic_Bench"));
        s.reset();
        if (s.pins.containsKey("DIVISION")) {
            if (args.length < 4) throw new IllegalArgumentException("Shared bench requires mode: 0=MUL, 1=DIV");
            s.set("DIVISION", Integer.parseInt(args[3]));
        }
        s.set("A", Integer.parseInt(args[1]));
        s.set("B", Integer.parseInt(args[2]));
        s.set("START", 1);
        s.settle();
        System.out.println("edge,low,high,busy,done,iterations,arithmetic_cycles");
        for (int n = 0; n < 258; n++) {
            s.edge();
            System.out.printf("%d,%d,%d,%d,%d,%d,%d%n", n, s.get("LOW"), s.get("HIGH"),
                s.get("BUSY"), s.get("DONE"), s.get("ITERATIONS"), s.get("ARITH_CYCLES"));
            if (s.get("DONE") == 1) {
                System.exit(0);
            }
            s.set("START", 0);
            s.settle();
        }
        throw new AssertionError("No terminal edge");
    }
}
