# src/experiments.py
import math
from qiskit import QuantumCircuit, transpile
from qiskit.circuit import ClassicalRegister
from qiskit_aer import Aer
from qiskit_aer.noise import NoiseModel, depolarizing_error
from qiskit.visualization import plot_histogram

from src import bell_visualizer as bv

# ---------- CHSH helpers ----------
def rotate_to_axis(qc: QuantumCircuit, qubit: int, axis: str):
    """
    Rotate so that a Z measurement is equivalent to measuring along `axis`.
    axis ∈ {"Z","X","X+Z","X-Z"}
    """
    axis = axis.upper()
    if axis == "Z":
        return
    if axis == "X":
        qc.h(qubit)
    elif axis == "X+Z":
        qc.ry(-math.pi/4, qubit)
    elif axis == "X-Z":
        qc.ry(math.pi/4, qubit)
    else:
        raise ValueError("axis must be Z, X, X+Z, or X-Z")

def measure_settings(qc_base: QuantumCircuit, A: str, B: str, shots=20_000):
    qc = qc_base.copy()
    creg = ClassicalRegister(2, "m")
    qc.add_register(creg)
    rotate_to_axis(qc, 0, A)
    rotate_to_axis(qc, 1, B)
    qc.measure(0, creg[0]); qc.measure(1, creg[1])
    return bv.simulate_counts(qc, shots=shots)

def correlator(counts: dict) -> float:
    """E = P(00)+P(11) - P(01) - P(10)."""
    total = sum(counts.values())
    p = {k: v/total for k, v in counts.items()}
    return (p.get('00',0)+p.get('11',0)) - (p.get('01',0)+p.get('10',0))

def run_chsh(qc_bell: QuantumCircuit, shots=20_000) -> float:
    E_AB   = correlator(measure_settings(qc_bell, "Z", "X+Z", shots))
    E_ABp  = correlator(measure_settings(qc_bell, "Z", "X-Z", shots))
    E_ApB  = correlator(measure_settings(qc_bell, "X", "X+Z", shots))
    E_ApBp = correlator(measure_settings(qc_bell, "X", "X-Z", shots))
    return E_AB + E_ABp + E_ApB - E_ApBp

# ---------- rotations demo ----------
def rotate_then_measure(qc: QuantumCircuit, basis="Z", theta=0.0, phi=0.0, lam=0.0):
    """Apply U(theta,phi,lam) on q0, then measure in chosen basis."""
    qc2 = qc.copy()
    qc2.u(theta, phi, lam, 0)
    return bv.measure_in_basis(qc2, basis)

# ---------- noise demo ----------
def simulate_counts_noisy(qc: QuantumCircuit, shots=4000, p1=0.02, p2=0.04):
    sim = Aer.get_backend("aer_simulator")
    tqc = transpile(qc, sim)
    noise = NoiseModel()
    noise.add_all_qubit_quantum_error(depolarizing_error(p1, 1), ['h','x','z','ry','u'])
    noise.add_all_qubit_quantum_error(depolarizing_error(p2, 2), ['cx'])
    res = sim.run(tqc, shots=shots, noise_model=noise).result()
    return res.get_counts()

def run_noise_chsh(qc_bell: QuantumCircuit, p1=0.02, p2=0.04, shots=20_000) -> float:
    """Temporarily monkey-patch bv.simulate_counts to include noise."""
    orig = bv.simulate_counts
    def noisy(qc, shots=shots): return simulate_counts_noisy(qc, shots=shots, p1=p1, p2=p2)
    bv.simulate_counts = noisy
    try:
        S = run_chsh(qc_bell, shots=shots)
    finally:
        bv.simulate_counts = orig
    return S

# ---------- quick CLI run ----------
if __name__ == "__main__":
    bell = bv.build_bell("phi_plus")

    # CHSH (ideal)
    S = run_chsh(bell)
    print(f"CHSH S (ideal) ≈ {S:.3f}")

    # Rotations example
    for th in [0.0, 0.7, 1.4]:
        counts = bv.simulate_counts(rotate_then_measure(bell, "X", theta=th))
        print("theta=", th, counts)

    # Noisy CHSH
    S_noisy = run_noise_chsh(bell, p1=0.02, p2=0.04)
    print(f"CHSH S (noisy) ≈ {S_noisy:.3f}")
