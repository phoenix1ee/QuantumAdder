# QuantumComputation Project
## Implementation and Analysis of Carry-Efficient Quantum Ripple-Carry Addition and Subtraction with Cirq

> *"Scalable arithmetic, minimum qubits — reversible n-bit quantum addition and subtraction with just a single carry ancilla."*

- **Course**: Quantum Computation
- **Project Category**: Quantum Programming (Cirq)
- **Author**: SF LEE
- **Date**: December 2026

---

## Project Overview

Reversible arithmetic circuits form the computational backbone of major quantum algorithms such as Shor's factoring and discrete logarithm algorithms. Given the limited number of usable qubits on current quantum hardware, **ancillary qubit count** and **circuit depth** are primary bottlenecks—especially in earlier designs such as the Vedral–Barenco–Ekert (VBE) adder, which allocates $O(n)$ scratch qubits to store intermediate carry bits across an $n$-bit addition.

Based on the carry-efficient ripple-carry algorithm by **S. A. Cuccaro et al. (2004)**, this project implements, verifies, and analyzes an **in-place quantum ripple-carry addition and subtraction circuit** in **Python** using Google's **Cirq** framework. Regardless of input bit-width $n$, the circuit requires only **1 ancillary incoming-carry qubit** ($c_0$) and **1 optional carry-out / overflow qubit** ($z$). The repository includes the parameterized Cirq circuit builder and simulation scripts (`src/`), introductory Cirq notebooks (`QuantumCircuitExamples/`), and the accompanying paper ([QuantumAdder_paper_final_v2.pdf](QuantumAdder_paper_final_v2.pdf)) featuring step-by-step tutorials, truth/trace tables, `quantikz` circuit diagrams, and resource scaling benchmarks.

---

## Circuit Mechanics & Design Summary

### Notation
- **Inputs**: Two $n$-bit unsigned integers $A = a_{n-1}\cdots a_0$ and $B = b_{n-1}\cdots b_0$ ($a_0, b_0$ are least-significant bits; $a_{n-1}, b_{n-1}$ are most-significant bits).
- **In-Place Outputs**: Register $A$ is restored to its original value $a_{n-1}\cdots a_0$, while register $B$ is overwritten with the $n$-bit sum (or difference) $S = s_{n-1}\cdots s_0$.
- **Ancillary Qubits**: Initial incoming carry bit $c_0$ (initialized to $0$ for standard addition) and final overflow / carry-out bit $z$ ($s_n$). Intermediate carries $c_1 \dots c_n$ are synthesized in place on $a_0 \dots a_{n-1}$ without extra scratch qubits.

### 1. Basic Building Blocks: `MAJ` and `UMA`

- **Majority (`MAJ`) Gate** (2 `CNOT` + 1 `TOFFOLI`):
  Computes the majority carry $c_{i+1} = a_i b_i \oplus a_i c_i \oplus b_i c_i$ into wire $a_i$ during the forward ripple from LSB to MSB:

$$
\mathrm{MAJ} \lvert c_i\rangle \lvert b_i\rangle \lvert a_i\rangle = \lvert c_i \oplus a_i\rangle \lvert b_i \oplus a_i\rangle \lvert c_{i+1}\rangle
$$

- **UnMajority-and-Add (`UMA`) Gate** (2 `X` + 3 `CNOT` + 1 `TOFFOLI` parallelizable version):
  Uncomputes the carry state backward from MSB to LSB, restoring $a_i$ and $c_i$ while writing sum bit $s_i = a_i \oplus b_i \oplus c_i$ into $b_i$:
  
$$
\mathrm{UMA} \lvert c_i \oplus a_i\rangle \lvert b_i \oplus a_i\rangle \lvert c_{i+1}\rangle = \lvert c_i\rangle \lvert s_i\rangle \lvert a_i\rangle
$$
  
  While Cuccaro et al. also define a 2-`CNOT` `UMA` gate, this project implements the **3-`CNOT` + 2-`X` version** (`X` → `CNOT` → `TOFFOLI` → `X` → `CNOT` → `CNOT`) to maximize gate parallelism across neighboring bit pairs.

### 2. Parallelized Addition Circuit

For an $n$-bit input, $n$ `MAJ` stages ripple carries forward up to a central `CNOT(a_{n-1}, z)` overflow gate, followed by $n$ `UMA` stages rippling backward. Independent gates across adjacent bit stages are scheduled into shared `cirq.Moment` time slices (similar to instruction pipelining):
- All initial `CNOT(a_i, b_i)` gates across `MAJ` blocks execute in a single opening time slice, and all final `CNOT(a_i, b_i)` gates across `UMA` blocks execute in a single closing time slice.
- Non-dependent `TOFFOLI`, `CNOT`, and `X` operations from neighboring `MAJ` / `UMA` blocks overlap across interior moments.
- Boundary simplifications at bit $0$ and at the `MAJ`–`UMA` junction are intentionally omitted to preserve the uniform symmetry of all $n$ `MAJ`/`UMA` pairs (adding only 4 constant moments while maintaining linear $2n + 8$ depth).

### 3. Reversible Subtraction Circuit

Because every elementary gate in the adder (`X`, `CNOT`, `TOFFOLI`) is unitary and self-inverse, reversible subtraction can be realized in two ways:

1. **Method 1 — Inverse Addition Circuit (${ADD}^{-1} = U^{-1}$)**:
   Reversing the gate order of the addition unitary $U = U_k \cdots U_1$ yields $U^{-1} = U_1 \cdots U_k$, subtracting subtrahend $A$ from minuend $B$ in place ($B \leftarrow B - A$).
2. **Method 2 — Reusing the Adder via Two's Complement ($A - B = A + B'$, Implemented)**:
   Rather than building a separate reversed circuit, the forward adder is reused directly by inserting a single leading `cirq.Moment` of $n + 1$ Pauli-`X` gates that bitwise-inverts all qubits of $B$ and flips incoming carry $c_0$ from $0$ to $1$ ($B' = \overline{B} + 1$). This computes $(A - B) \bmod 2^n$ in register $B$ for both signed and unsigned representations (with $z$ usable as a comparison/carry flag) at the cost of only 1 extra time slice.

---

## Cirq Implementation & Results

### Implemented Module & Scripts (`src/`)
- **[cuccaro_arithmetic.py](src/cuccaro_arithmetic.py)**:
  - `create_adder(input_bitwidth: int)`: Builds the moment-sliced $n$-bit Cirq addition circuit for arbitrary $n \ge 1$, returning `(circuit, print_order, state_order)`.
  - `create_input_abcz(bit_width, a, b, c, z)`: Formats unsigned integer inputs $(A, B, c_0, z)$ into a binary computational basis string matching `state_order`.
  - `extract_output_abcz(state_vector, bit_width)`: Parses `results.dirac_notation()` from `cirq.Simulator` back into integer outputs `(A, S, c0, z)`.
- **[adder_test.py](src/adder_test.py)**: Demonstrates 3-bit unsigned addition ($n = 3, A = 3, B = 2, c_0 = 0, z = 0$), printing the 8-qubit Cirq diagram and verifying output `(3, 5, 0, 0)` ($3 + 2 = 5$).
- **[subtract_test.py](src/subtract_test.py)**: Demonstrates 4-bit two's-complement subtraction ($n = 4, A = 15, B = 5$) by prepending the `X`-gate moment on $B$ and $c_0$, printing the 10-qubit Cirq diagram and verifying output `(15, 10, 1, 1)` ($15 - 5 = 10$).
- **Exhaustive Verification**: Validated across all 3-bit and 4-bit input combinations against $(A + B) \bmod 8$ and $(A - B) \bmod 16$ (with unsigned modular wrap-around on negative differences, e.g., $3 - 5 \equiv 14 \pmod{16}$).

### Resource Scaling Comparison ($n$-Bit Inputs)

Including single-qubit Pauli-`X` gates alongside `CNOT` and `TOFFOLI` counts, the implemented circuits scale predictably with bit-width $n$:

| Circuit | Qubits (In/Out) | `CNOT` Count | `TOFFOLI` Count | `X` Count | Total Gates | Circuit Depth |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Implemented Adder** | $2n + 2$ | $5n + 1$ | $2n$ | $2n$ | $9n + 1$ | $2n + 8$ |
| **Implemented Subtractor** | $2n + 2$ | $5n + 1$ | $2n$ | $3n + 1$ | $10n + 2$ | $2n + 9$ |
| **VBE Adder** (1996) | $3n + 1$ | $4n - 2$ | $4n - 2$ | $0$ | $8n - 4$ | $6n - 2$ |

- **Comparison with VBE Adder**: Trades $\sim n$ to $2n$ additional gates (primarily single-qubit `X` gates) for $\sim n$ fewer ancillary qubits ($\approx 33\%$ reduction in register width) and $\sim 4n$ shallower circuit depth ($\approx 66\%$ depth reduction), while halving the `TOFFOLI` count from $4n - 2$ to $2n$.
- **Comparison with QFT Adder**: While Quantum Fourier Transform (QFT) adders require zero ancillary qubits for modular addition and extend naturally to controlled weighted sums, the implemented ripple-carry circuits avoid long-range controlled-phase interactions between distant qubits (mitigating hardware noise) and maintain a linear $O(n)$ gate count rather than the quadratic $O(n^2)$ gate count of QFT addition.

---

## Repository Structure

```text
QuantumComputation/
├── README.md                                  # Master repository documentation (this file)
├── QuantumAdder_paper_final_v2.pdf            # Accompanying paper
├── src/                                       # Cirq implementation & simulation scripts
│   ├── __init__.py                            # Package exports
│   ├── cuccaro_arithmetic.py                  # Arbitrary-bitwidth Cuccaro circuit builder & I/O helpers
│   ├── adder_test.py                          # 3-bit addition simulation & circuit diagram demo
│   └── subtract_test.py                       # 4-bit two's-complement subtraction simulation demo
└── QuantumCircuitExamples/                    # Introductory & exploratory Cirq circuit notebooks
    ├── example1.ipynb                         # Multi-qubit gates, Moments, Simulator & measurement sampling
    ├── traversal.ipynb                        # Controlled-gate 3-qubit cycle traversal experiments
    └── traversal2.ipynb                       # 2- and 3-qubit controlled cycle traversal variations
```

---

## Tool Requirements & Setup

### Software Versions
1. **Python**: `3.13.5` (compatible with Python `>= 3.11`)
2. **Cirq**: `1.7.0`
3. **Supporting Libraries**: `numpy` (`2.5.4`), `jupyterlab` (`4.6.4`) / `ipykernel` (`7.4.0`)
4. **LaTeX Paper (`main.tex`)**: Overleaf (compile with **XeLaTeX** or **LuaLaTeX** for `fontspec` / `DejaVu Sans Mono` Unicode circuit diagrams, plus `jmlr2e.sty`).

### Running the Cirq Simulations

1. **Create and activate a virtual environment** (Windows PowerShell):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   *(On macOS/Linux: `python3 -m venv .venv && source .venv/bin/activate`)*

2. **Install dependencies**:
   ```powershell
   pip install cirq numpy jupyterlab ipykernel
   ```

3. **Run the addition and subtraction simulation scripts**:
   ```powershell
   cd src
   python adder_test.py
   python subtract_test.py
   ```

---

## References

- S. A. Cuccaro, T. G. Draper, S. A. Kutin, and D. P. Moulton, "A new quantum ripple-carry addition circuit," *arXiv preprint quant-ph/0410184*, 2004.
- V. Vedral, A. Barenco, and A. Ekert, "Quantum networks for elementary arithmetic operations," *Physical Review A*, vol. 54, no. 1, pp. 147–153, 1996.
- L. Ruiz-Perez and J. C. Garcia-Escartin, "Quantum arithmetic with the Quantum Fourier Transform," *Quantum Information Processing*, vol. 16, no. 6, p. 152, 2017 (`arXiv:1411.5949`).
- T. G. Draper, "Addition on a quantum computer," *arXiv preprint quant-ph/0008033*, 2000.
- P. W. Shor, "Polynomial-time algorithms for prime factorization and discrete logarithms on a quantum computer," *SIAM Journal on Computing*, vol. 26, no. 5, pp. 1484–1509, 1997.
- Cirq Developers, *Cirq: A Python framework for creating, editing, and invoking NISQ circuits*, https://quantumai.google/cirq (`doi:10.5281/zenodo.4062499`).
