# Simulator compatibility and installation

Use **Logisim Evolution 4.1.0** for all nine experimental computers. The XML source attribute of each is `4.1.0`. The [official release](https://github.com/logisim-evolution/logisim-evolution/releases/tag/v4.1.0) provides platform installers and the portable [all-platform JAR](https://github.com/logisim-evolution/logisim-evolution/releases/download/v4.1.0/logisim-evolution-4.1.0-all.jar). Later versions have not been validated for these experiments. Component defaults, appearances and saved connections can change between versions; do not accept an automatic migration of the reference files.

## Install and verify

Install a **JDK 21**, which includes both `java` and `javac`. An application installer may bundle its own runtime but does not replace the compiler required by the automated tests. Python 3.10 or newer is required for generation and the portable test runner. The verified environment includes the official 4.1.0 JAR with OpenJDK 21.0.13 on Linux. The locally installed distribution build also reports 4.1.0 and was tested with Java 27. Use Java 21 as the reproducibility baseline.

Download the all-platform JAR from the release above, retain it outside the repository, and run:

```sh
java -version
javac -version
java -jar /path/to/logisim-evolution-4.1.0-all.jar --version
java -jar /path/to/logisim-evolution-4.1.0-all.jar
```

The simulator command must report `Logisim-evolution v4.1.0`. The official JAR's SHA-256 is `fe6386a3217a591bcc311a4eda49e1f43a389b499dd3d0f6f40f344fc85f2577`. The CI workflow checks this exact asset. If commands are not found, add the JDK's `bin` directory to PATH. The runner also accepts `JAVA` and `JAVAC` environment variables pointing to the executables.

On Windows, install the JDK and use PowerShell with `python` and quoted paths, for example `java -jar "C:\Tools\logisim-evolution-4.1.0-all.jar"`. On macOS, use the JAR or matching architecture installer and install a JDK separately for tests. On Linux, the JAR avoids distribution packages that may move to a newer simulator. The Python runner constructs platform-specific Java classpaths. Windows and macOS execution has not been tested in this project; Linux is the verified platform.

## Archived source versions

| Repository file | Recorded source version | Use |
|---|---|---|
| [Badreddine's SAP-1](../simulations/sap-1/badreddine-el-habra/sap1-pc-memory-control.circ) | 4.1.0 | Open with the original 4.1.0 version; historical manual-control submission |
| [Ihab's SAP-1](../simulations/sap-1/ihab-mahiaoui/Our_8Bit_Computer.circ) | 5.0.0 | Use the originating 5.0.0 environment; not part of the 4.1.0 regression suite |
| [Four multipliers](../simulations/multiplication/badreddine-el-habra/) | 4.1.0 | Verified integrated experiments |
| [Four dividers](../simulations/division/ihab-mahiaoui/) | 4.1.0 | Verified integrated experiments retaining binary MUL |
| [Shared computer](../simulations/final/sap1-mul-div.circ) | 4.1.0 | Final shared MUL/DIV implementation |

The archived 5.0.0 source label is not a claim that this project has tested that simulator. Do not downgrade or resave that archive with 4.1.0. Untracked personal root-level circuit copies are not part of the published project.

Open a copy of a circuit using **File → Open**, then select `main` or `Arithmetic_Bench` in the left project tree. Experiments modify simulated inputs and RAM; they need not rewrite the circuit file. Close without saving when inspecting a reference. For deliberate modifications, use **Save As** to a separate path, retain the original source version, and inspect the XML diff before contributing. [Experimentation guide](experimentation-guide.md).
