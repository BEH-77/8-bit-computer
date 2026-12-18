# References

The numbered references below apply throughout the repository. Equations describing the implemented datapaths are derived from the circuit connections. The [multiplication tests](multiplication/testing.md) and [division tests](division/testing.md) link to the measurement records and explain how to reproduce the results.

<a id="ref-1"></a>
[1] A. P. Malvino and J. A. Brown, *Digital Computer Electronics*, 3rd ed. Lake Forest, IL, USA, Glencoe/McGraw-Hill, 1993. ISBN 0-02-800594-5. The SAP-1 architecture provides the project's instruction and datapath model. Bibliographic details were verified against the title and copyright pages. [University-hosted book scan](https://ocw.cs.pub.ro/courses/_media/soc/cursuri/367026792-digital-computer-electronics-albert-paul-malvino-and-jerald-a-brown-pdf_1_.pdf).

<a id="ref-2"></a>
[2] B. Parhami, *Computer Arithmetic: Algorithms and Hardware Designs*, 2nd ed. New York, NY, USA, Oxford University Press, 2010. ISBN 978-0-19-532848-6. This work supplies the broader framework for iterative arithmetic and parallel reduction. Edition, title, publisher, and year were verified on the author's university page. [Author's book page](https://web.ece.ucsb.edu/~parhami/text_comp_arit.htm).

<a id="ref-3"></a>
[3] C. S. Wallace, “A Suggestion for a Fast Multiplier,” *IEEE Transactions on Electronic Computers*, vol. EC-13, no. 1, pp. 14–17, Feb. 1964, doi 10.1109/PGEC.1964.263830. This is the original publication underlying the carry-save reduction principle used by M4. [DOI](https://doi.org/10.1109/PGEC.1964.263830), [university-hosted paper](https://www.ece.ucdavis.edu/~vojin/CLASSES/EEC280/Web-page/papers/Arithmetic/Wallace_mult.pdf).

<a id="ref-4"></a>
[4] Logisim-evolution Developers, “Version 4.1.0,” Logisim-evolution, Feb. 15, 2026. Version 4.1.0 is the simulator used for the arithmetic experiments. [Official release](https://github.com/logisim-evolution/logisim-evolution/releases/tag/v4.1.0), [versioned user-guide sources](https://github.com/logisim-evolution/logisim-evolution/tree/v4.1.0/src/main/resources/doc/en/html).

<a id="ref-5"></a>
[5] Logisim-evolution Developers, “Register.java” and “Ram.java,” Logisim-evolution source code, tag v4.1.0. These sources define the primitive register and memory behavior used when interpreting the experimental circuits. [Register source](https://github.com/logisim-evolution/logisim-evolution/blob/v4.1.0/src/main/java/com/cburch/logisim/std/memory/Register.java), [RAM source](https://github.com/logisim-evolution/logisim-evolution/blob/v4.1.0/src/main/java/com/cburch/logisim/std/memory/Ram.java).

<a id="ref-6"></a>
[6] Logisim-evolution Developers, “CircuitState.java” and “Propagator.java,” Logisim-evolution source code, tag v4.1.0. The automated fixture uses this simulation engine to evaluate the saved circuits after each input transition. [Circuit-state source](https://github.com/logisim-evolution/logisim-evolution/blob/v4.1.0/src/main/java/com/cburch/logisim/circuit/CircuitState.java), [propagator source](https://github.com/logisim-evolution/logisim-evolution/blob/v4.1.0/src/main/java/com/cburch/logisim/circuit/Propagator.java).

Online references were checked on December 18, 2026. Historical contributor test reports are retained in [testing](testing.md). Their original narratives are available only through the repository's contribution records, so they are treated as reported observations.

<a id="ref-7"></a>
[7] J. E. Robertson, “A New Class of Digital Division Methods,” *IRE Transactions on Electronic Computers*, vol. EC-7, no. 3, pp. 218–222, Sep. 1958, doi 10.1109/TEC.1958.5222579. This publication provides historical context for quotient-digit selection. The project D4 uses the explicitly documented nonredundant digits 0–3 and parallel trial subtraction. Bibliographic details were checked against registered DOI metadata and a university arithmetic-course bibliography. [DOI](https://doi.org/10.1109/TEC.1958.5222579), [university bibliography](https://www.ece.ucdavis.edu/~vojin/CLASSES/EPFL/Course-Description.htm).
