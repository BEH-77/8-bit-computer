import com.cburch.logisim.Main;
import com.cburch.logisim.circuit.CircuitState;
import com.cburch.logisim.comp.ComponentDrawContext;
import com.cburch.logisim.file.Loader;
import com.cburch.logisim.proj.Project;
import java.awt.Canvas;
import java.awt.Color;
import java.awt.RenderingHints;
import java.awt.image.BufferedImage;
import java.io.File;
import javax.imageio.ImageIO;

/** Export a static circuit image directly from the Logisim renderer. */
public class RenderCircuit {
    public static void main(String[] args) throws Exception {
        Main.headless = true;
        try {
            export(args);
            System.exit(0);
        } catch (Exception error) {
            error.printStackTrace();
            System.exit(1);
        }
    }

    static void export(String[] args) throws Exception {
        var file = new Loader(null).openLogisimFile(new File(args[0]));
        var circuit = file.getCircuit(args[1]);
        if (circuit == null) {
            throw new IllegalArgumentException("Unknown circuit: " + args[1]);
        }
        var state = CircuitState.createRootState(new Project(file), circuit, Thread.currentThread());
        state.getPropagator().propagate();
        var reference = new BufferedImage(1, 1, BufferedImage.TYPE_INT_RGB).createGraphics();
        var bounds = circuit.getBounds(reference);
        reference.dispose();
        // Allow room for pin and tunnel labels extending beyond the component bounds.
        int margin = 165;
        var image = new BufferedImage(bounds.getWidth() + 2 * margin,
            bounds.getHeight() + 2 * margin, BufferedImage.TYPE_INT_RGB);
        var graphics = image.createGraphics();
        graphics.setColor(Color.WHITE);
        graphics.fillRect(0, 0, image.getWidth(), image.getHeight());
        graphics.translate(margin - bounds.getX(), margin - bounds.getY());
        graphics.setColor(Color.BLACK);
        graphics.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        var context = new ComponentDrawContext(new Canvas(), circuit, state, graphics, graphics, true);
        context.setShowState(false);
        circuit.draw(context, null);
        graphics.dispose();
        if (!ImageIO.write(image, "png", new File(args[2]))) {
            throw new IllegalStateException("No PNG writer is available");
        }
    }
}
