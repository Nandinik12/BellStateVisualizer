# src/teleportation.py
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit.visualization import plot_histogram
import argparse
import numpy as np

def prep_unknown_by_angles(qc, theta=np.pi/4, phi=0.0):
    """Prepare |ψ⟩ = cos(theta/2)|0⟩ + e^{iφ} sin(theta/2)|1⟩ on qubit 0."""
    qc.ry(theta, 0)
    qc.rz(phi, 0)

def teleport(theta=np.pi/4, phi=0.0):
    """
    Teleport an arbitrary 1-qubit state parameterized by (theta, phi).
    q0: unknown, q1: Alice, q2: Bob
    """
    qc = QuantumCircuit(3, 2)

    # (1) prepare unknown state on q0
    prep_unknown_by_angles(qc, theta, phi)

    # (2) share Bell pair between q1 (Alice) and q2 (Bob)
    qc.h(1); qc.cx(1, 2)

    # (3) Alice's Bell-basis measurement on (q0, q1)
    qc.cx(0, 1); qc.h(0)
    qc.measure(0, 0); qc.measure(1, 1)

    # (4) Conditional corrections on Bob (use control-flow if_test)
    # Apply X if the *second* classical bit (bit1) is 1
    with qc.if_test((qc.clbits[1], 1)):
        qc.x(2)
    # Apply Z if the *first* classical bit (bit0) is 1
    with qc.if_test((qc.clbits[0], 1)):
        qc.z(2)

    return qc

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--theta", type=float, default=np.pi/4, help="polar angle (radians)")
    ap.add_argument("--phi",   type=float, default=0.0,      help="azimuthal phase (radians)")
    args = ap.parse_args()

    sim = AerSimulator()
    qc = teleport(theta=args.theta, phi=args.phi)
    res = sim.run(transpile(qc, sim), shots=4096).result()
    print(res.get_counts())
    try:
        plot_histogram(res.get_counts(), title="Teleportation outcomes").show()
    except Exception:
        pass
