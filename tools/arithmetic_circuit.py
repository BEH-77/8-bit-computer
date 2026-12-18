"""Write editable Logisim Evolution 4.1 circuits from named wires and primitives."""
from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
LIBRARIES = ("Wiring", "Gates", "Plexers", "Arithmetic", "FPArithmetic",
             "Memory", "I/O", "TTL", "TCL", "Base")


def attributes(element, values):
    for key, value in values.items():
        ET.SubElement(element, "a", name=key, val=str(value))


def loc(x, y):
    return f"({x},{y})"


@dataclass(frozen=True)
class Net:
    name: str
    width: int


class Project:
    def __init__(self):
        self.xml = ET.Element("project", source="4.1.0", version="1.0")
        for index, name in enumerate(LIBRARIES):
            ET.SubElement(self.xml, "lib", name=str(index), desc=f"#{name}")
        ET.SubElement(self.xml, "main", name="main")
        attributes(ET.SubElement(self.xml, "options"),
                   {"gateUndefined": "error", "simlimit": 10000, "simrand": 0})
        bar = ET.SubElement(self.xml, "toolbar")
        for name in ("Poke Tool", "Edit Tool", "Wiring Tool", "Text Tool"):
            ET.SubElement(bar, "tool", lib="9", name=name)

    def save(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        ET.indent(self.xml)
        path.write_text('<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
                        + ET.tostring(self.xml, encoding="unicode") + "\n")


class Circuit:
    def __init__(self, project, name, inputs=(), outputs=(), columns=4, cell=340,
                 caption=None):
        self.name = name.replace(" ", "_").replace("-", "_")
        self.xml = ET.SubElement(project.xml, "circuit", name=self.name)
        attributes(self.xml, {"appearance": "custom" if name != "main" else "logisim_evolution"})
        self.widths = {}
        self.inputs = dict(inputs)
        self.outputs = dict(outputs)
        self.ports = {}
        self.columns = columns
        self.cell = cell
        self.row = 0
        self.index = 0
        self.colour = "#1c4966"
        self.tracked = {}
        if name != "main":
            appearance = ET.SubElement(self.xml, "appear")
            height = 40 + 20 * max(len(inputs), len(outputs))
            ET.SubElement(appearance, "rect", x="40", y="40", width="190",
                          height=str(height), fill="#edf5fa", stroke="#1c4966",
                          **{"stroke-width": "2"})
            title = ET.SubElement(appearance, "text", x="135", y="62",
                                  **{"font-size": "13", "font-weight": "bold",
                                     "text-anchor": "middle", "fill": "#1c4966"})
            title.text = name
            ET.SubElement(appearance, "circ-anchor", x="36", y="36", width="8",
                          height="8", facing="east")
        self.heading(caption or name, row=0)
        for spec, is_output in ((inputs, False), (outputs, True)):
            for index, (label, width) in enumerate(spec):
                x, y = (880 if is_output else 220) + 300 * (index // 5), 130 + 40 * (index % 5)
                self.pin(label, width, x, y, is_output)
                if name == "main":
                    continue
                px, py = (230 if is_output else 40), 80 + index * 20
                self.ports[label] = (px - 40, py - 40)
                ET.SubElement(appearance, "circ-port", x=str(px - 4), y=str(py - 4),
                              width="8", height="8", pin=f"{x},{y}",
                              dir="out" if is_output else "in")
                port_label = ET.SubElement(
                    appearance, "text", x=str(px - 10 if is_output else px + 10),
                    y=str(py + 4), **{"font-size": "10", "fill": "#1c4966",
                                      "text-anchor": "end" if is_output else "start"})
                port_label.text = label.replace("_", " ")
        self.row = 310

    def comp(self, lib, kind, x, y, **attrs):
        values = {"name": kind, "loc": loc(x, y)}
        if lib is not None:
            values["lib"] = str(lib)
        attributes(ET.SubElement(self.xml, "comp", **values), attrs)

    def wire(self, p, q):
        if p != q:
            ET.SubElement(self.xml, "wire", **{"from": loc(*p), "to": loc(*q)})

    def net(self, name, width):
        assert self.widths.setdefault(name, width) == width, (self.name, name, width)
        return Net(name, width)

    def link(self, net, x, y, direction="west", distance=20):
        self.net(net.name, net.width)
        dx, dy = {"east": (distance, 0), "west": (-distance, 0),
                  "south": (0, distance), "north": (0, -distance)}[direction]
        end = (x + dx, y + dy)
        facing = {"east": "west", "west": "east", "south": "north", "north": "south"}
        self.wire((x, y), end)
        self.comp(0, "Tunnel", *end, facing=facing[direction], width=net.width,
                  label=net.name, labelfont="SansSerif plain 10")

    def pin(self, label, width, x, y, output=False):
        direction = "west" if output else "east"
        self.comp(0, "Pin", x, y, facing=direction, width=width,
                  type="output" if output else "input", label=label,
                  appearance="classic", radix=16 if width > 4 else 2)
        net_name = "MANUAL_CLK" if self.name == "main" and label == "CLK" else label
        self.link(self.net(net_name, width), x, y, direction)

    def heading(self, title, row=None):
        if row is None:
            self.flush()
            row = self.row
            self.row += 60
        self.comp(9, "Text", 80, row + 60, text=title, halign="left",
                  font="SansSerif bold 18", color=self.colour)

    def flush(self):
        if self.index:
            self.row += 190
            self.index = 0

    def slot(self):
        point = (230 + self.index * self.cell, self.row + 100)
        self.index += 1
        if self.index == self.columns:
            self.flush()
        return point

    def fan_in(self, x, y, nets, offsets):
        """Spread inputs at 20-pixel intervals while preserving their port order."""
        center = (offsets[0] + offsets[-1]) // 2
        center = center // 10 * 10
        for index, (net, offset) in enumerate(zip(nets, offsets)):
            separated = 20 * index - 10 * (len(nets) - 1) + center
            if len(nets) <= 3 or separated == offset:
                self.link(net, x, y + offset)
                continue
            # The outside branches bend closer to the symbol than the inner branches.
            bend = x - 10 * (min(index, len(nets) - 1 - index) + 1)
            self.wire((x, y + offset), (bend, y + offset))
            self.wire((bend, y + offset), (bend, y + separated))
            self.link(net, bend, y + separated)

    def const(self, width, value=0):
        label = f"K{width}_{value:X}"
        if label not in self.tracked:
            self.tracked[label] = self.net(label, width)
        return self.tracked[label]

    def finish(self):
        if not self.tracked:
            return
        self.heading("Constants  ·  K<width>_<hex>")
        for net in self.tracked.values():
            number = int(net.name.split("_")[1], 16)
            x, y = self.slot()
            self.comp(0, "Constant", x, y, width=net.width, value=hex(number))
            self.link(net, x, y, "east")

    def gate(self, kind, output, *args):
        x, y = self.slot()
        width = args[0].width
        assert all(a.width == width for a in args)
        count = len(args)
        name = f"{kind} Gate"
        if kind == "NOT":
            self.comp(1, name, x, y, width=width, size=30)
            offsets, axis = (0,), 30
        else:
            assert 2 <= count <= 8
            self.comp(1, name, x, y, width=width, inputs=count, size=50)
            axis = 60 if kind in ("XOR", "NOR", "NAND") else 50
            offsets = [10*i - 5*(count - 1) if count % 2
                       else 10*i - 5*count + (10 if i >= count//2 else 0)
                       for i in range(count)]
            if count == 3:
                offsets = [-20, 0, 20]
            if count == 2:
                offsets = [-20, 20]
        self.fan_in(x - axis, y, args, offsets)
        out = self.net(output, width)
        self.link(out, x, y, "east")
        return out

    def switch(self, output, select, *args):
        x, y = self.slot()
        width = args[0].width
        count = len(args)
        assert count in (2, 4) and 2**select.width == count
        assert all(a.width == width for a in args)
        self.comp(2, "Multiplexer", x, y, width=width, select=select.width,
                  size=40, enable="false")
        offsets = (-10, 10) if count == 2 else (-20, -10, 0, 10)
        self.fan_in(x - (30 if count == 2 else 40), y, args, offsets)
        self.link(select, x - 20, y + 20, "south")
        out = self.net(output, width)
        self.link(out, x, y, "east")
        return out

    def adder(self, output, a, b, carry=None, carry_out=None, kind="Adder"):
        x, y = self.slot()
        assert a.width == b.width
        self.comp(3, kind, x, y, width=a.width)
        self.link(a, x - 40, y - 10)
        self.link(b, x - 40, y + 10)
        self.link(carry or self.const(1), x - 20, y - 20, "north")
        out = self.net(output, a.width)
        self.link(out, x, y, "east")
        if carry_out:
            flag = self.net(carry_out, 1)
            self.link(flag, x - 20, y + 20, "south")
            return out, flag
        return out

    def divider_display(self, output, a):
        x, y = self.slot()
        self.comp(3, "Divider", x, y, width=8)
        self.link(a, x - 40, y - 10)
        self.link(self.const(8, 10), x - 40, y + 10)
        self.link(self.const(8), x - 20, y - 20, "north")
        quotient, remainder = self.net(output + "_Q", 8), self.net(output + "_R", 8)
        self.link(quotient, x, y, "east")
        self.link(remainder, x - 20, y + 20, "south")
        return quotient, remainder

    def negate(self, output, a):
        x, y = self.slot()
        self.comp(3, "Negator", x, y, width=a.width)
        self.link(a, x - 40, y)
        out = self.net(output, a.width)
        self.link(out, x, y, "east")
        return out

    def register(self, output, data, enable=None, reset=None, clock=None):
        x, y = self.slot()
        self.comp(5, "Register", x, y, appearance="classic", width=data.width,
                  trigger="rising", label=output, labelloc="north")
        self.link(data, x - 30, y)
        self.wire((x - 30, y + 10), (x - 40, y + 10))
        self.wire((x - 40, y + 10), (x - 40, y + 30))
        self.link(enable or self.const(1, 1), x - 40, y + 30)
        self.link(clock or self.net("CLK", 1), x - 20, y + 20, "south", 20)
        self.link(reset or self.net("RESET", 1), x - 10, y + 20, "south", 50)
        out = self.net(output, data.width)
        self.link(out, x, y, "east")
        return out

    def buffer(self, output, data, enable):
        x, y = self.slot()
        self.comp(1, "Controlled Buffer", x, y, width=data.width, control="right")
        self.link(data, x - 20, y)
        self.link(enable, x - 10, y + 10, "south")
        self.link(self.net(output, data.width), x, y, "east")

    def ram(self, address, data, write):
        self.flush()
        x, y = self.slot()
        self.flush()
        self.comp(5, "RAM", x, y - 50, addrWidth=4, dataWidth=8, databus="bibus",
                  appearance="classic", trigger="rising", enables="line", line="single",
                  asyncread="true", type="nonvolatile", label="Program and data · 16 × 8")
        pins = (address, write, self.net("CLK", 1), data)
        for pin, port, bend, terminal in zip(pins, (-40, -20, -10, 10),
                                             (10, 20, 30, 10), (-60, -30, 0, 30)):
            self.wire((x, y + port), (x - bend, y + port))
            self.wire((x - bend, y + port), (x - bend, y + terminal))
            self.link(pin, x - bend, y + terminal)
        memory_data = self.net("RAM_DATA", 8)
        self.link(memory_data, x + 240, y + 10, "east")
        return memory_data

    def split(self, bus, *parts, mapping=None):
        """Map combined bits to groups, from least to most significant.

        The same primitive also joins nets. A None part marks an unused branch.
        """
        if len(parts) > 7:
            self.flush()
            x, y = self.slot()
            self.flush()
            self.row += 20 * (len(parts) - 6)
            origin = y - 50
        else:
            x, y = self.slot()
            origin = y - 20 * (len(parts) // 2)
        attrs = {"facing": "east", "appear": "right", "incoming": bus.width,
                 "fanout": len(parts), "spacing": 2}
        if mapping is None:
            mapping = [i for i, part in enumerate(parts) for _ in range(part.width)]
        assert len(mapping) == bus.width
        attrs.update({f"bit{i}": j if j is not None else "none" for i, j in enumerate(mapping)})
        self.comp(0, "Splitter", x, origin, **attrs)
        self.link(bus, x, origin)
        for i, part in enumerate(parts):
            if part is not None:
                self.link(part, x + 20, origin + 10 + 20 * i, "east")

    def cut(self, bus, output, start, width):
        out = self.net(output, width)
        if start == 0 and width == bus.width:
            if output != bus.name:
                self.alias(out, bus)
        else:
            # Logisim splitters require at least two branches. Give discarded bits a branch.
            self.split(bus, out, None, mapping=[
                0 if start <= i < start + width else 1 for i in range(bus.width)
            ])
        return out

    def join(self, output, *parts):
        out = self.net(output, sum(p.width for p in parts))
        self.split(out, *parts)
        return out

    def alias(self, out, inp):
        assert out.width == inp.width
        x, y = self.slot()
        self.link(inp, x, y)
        self.link(out, x, y, "east")
        return out

    def equals(self, name, bus, value):
        """Bit-pattern decoder. The reduction has one input per stored bit."""
        if bus.width == 1:
            out = self.net(name, 1)
            return self.alias(out, bus) if value else self.gate("NOT", name, bus)
        parts = [self.net(f"{name}_bit{i}", 1) for i in range(bus.width)]
        self.split(bus, *parts)
        return self.gate("AND", name, *[
            bit if value & (1 << i) else self.gate("NOT", f"{name}_n{i}", bit)
            for i, bit in enumerate(parts)
        ])

    def zero(self, name, bus):
        # A wide NOR with one gate and a splitter rather than individual inverters.
        parts = [self.net(f"{name}_bit{i}", 1) for i in range(bus.width)]
        self.split(bus, *parts)
        return self.gate("NOR", name, *parts)

    def instance(self, child, nets, x=None, y=None):
        assert set(nets) == set(child.ports), (child.name, set(child.ports) ^ set(nets))
        if x is None:
            self.flush()
            x, y = 250, self.row + 40
            self.row += 100 + max(dy for _, dy in child.ports.values())
        self.comp(None, child.name, x, y)
        for port, (dx, dy) in child.ports.items():
            self.link(nets[port], x + dx, y + dy,
                      "west" if port in child.inputs else "east")

    def interface(self, child, **nets):
        for name, width in (child.inputs | child.outputs).items():
            nets.setdefault(name, self.net(name, width))
        return nets
