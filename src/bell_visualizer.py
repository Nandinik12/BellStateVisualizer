# src/bell_visualizer.py
from qiskit import QuantumCircuit, transpile
from qiskit.circuit import ClassicalRegister
from qiskit.quantum_info import Statevector, partial_trace
from qiskit_aer import Aer
from qiskit.visualization import plot_bloch_multivector, plot_histogram
import numpy as np

# --- builders ---
def build_bell(state: str = "phi_plus") -> QuantumCircuit:
    """
    Build a 2-qubit Bell circuit (no measurements).
    state ∈ {"phi_plus","phi_minus","psi_plus","psi_minus"}
    """
    qc = QuantumCircuit(2, name=f"Bell({state})")
    qc.h(0)
    qc.cx(0, 1)

    if state == "phi_minus":
        qc.z(0)
    elif state == "psi_plus":
        qc.x(1)
    elif state == "psi_minus":
        qc.x(1); qc.z(0)
    elif state != "phi_plus":
        raise ValueError("Unknown Bell state")

    return qc

def measure_in_basis(qc: QuantumCircuit, basis: str = "Z") -> QuantumCircuit:
    """
    Return a copy of `qc` with basis-change gates, a *new* 2-bit ClassicalRegister,
    and explicit measurements qubit->classical bit.
    """
    qc_m = qc.copy()

    # basis change (before measuring)
    b = basis.upper()
    if b == "X":
        qc_m.h(0); qc_m.h(1)
    elif b == "Y":
        qc_m.sdg(0); qc_m.h(0)
        qc_m.sdg(1); qc_m.h(1)
    elif b == "Z":
        pass
    else:
        raise ValueError("basis must be Z, X, or Y")

    # Always add our own classical register to avoid weird states
    c = ClassicalRegister(2, "c")
    qc_m.add_register(c)

    # Explicit measurements to the new register
    qc_m.measure(0, c[0])
    qc_m.measure(1, c[1])
    return qc_m

# --- simulation/ viz ---
def simulate_counts(qc: QuantumCircuit, shots: int = 4000):
    sim = Aer.get_backend("aer_simulator")
    tqc = transpile(qc, sim)
    res = sim.run(tqc, shots=shots).result()
    return res.get_counts()

def show_statevector(qc: QuantumCircuit):
    """Return (statevector, matplotlib_figure)"""
    sv = Statevector.from_instruction(qc)
    fig = plot_bloch_multivector(sv)
    return sv, fig

def single_qubit_purities(sv: Statevector):
    """
    Return Tr(rho0^2), Tr(rho1^2) using .data arrays (version-agnostic).
    """
    rho0 = partial_trace(sv, [1])  # trace out qubit 1
    rho1 = partial_trace(sv, [0])  # trace out qubit 0
    p0 = float(np.trace(rho0.data @ rho0.data).real)
    p1 = float(np.trace(rho1.data @ rho1.data).real)
    return p0, p1
