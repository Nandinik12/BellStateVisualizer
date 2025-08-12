# src/superdense.py
from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer

def superdense(b0=0, b1=0) -> QuantumCircuit:
    """
    Send bits (b0,b1) where:
      b0 -> Z, b1 -> X on Alice's qubit of the shared Bell pair.
    """
    qc = QuantumCircuit(2, 2)
    # Share Bell
    qc.h(0); qc.cx(0, 1)
    # Alice encodes
    if b1: qc.x(0)
    if b0: qc.z(0)
    # Bob decodes
    qc.cx(0, 1); qc.h(0)
    qc.measure(0, 0); qc.measure(1, 1)
    return qc

if __name__ == "__main__":
    sim = Aer.get_backend("aer_simulator")
    from qiskit.visualization import plot_histogram
    for bits in [(0,0),(0,1),(1,0),(1,1)]:
        qc = superdense(*bits)
        res = sim.run(transpile(qc, sim), shots=1024).result()
        print(bits, res.get_counts())
        try:
            plot_histogram(res.get_counts(), title=str(bits)).show()
        except Exception:
            pass
