import pennylane as qp
import numpy as np

def occupation_numbers(expvals):
    """Convert the expectation values of a list of stabilizers into the
    occupation numbers of the corresponding anyons:
    - expectation value +1 -> occupation number 0 (no particle)
    - expectation value -1 -> occupation number 1 (one particle)
    """
    return np.round((1 - np.array(expvals)) / 2).astype(int)

def print_info(A, B):
    energy = -np.sum(A) - np.sum(B)
    ground_energy = -(len(A) + len(B))
    print("Total energy:                 ", np.round(energy, 3))
    print("Energy above the ground state:", np.round(energy - ground_energy, 3))
    print("Electric charges (vertices):  ", occupation_numbers(A))
    print("Magnetic vortices (faces):    ", occupation_numbers(B))

def star_operator(torus, vertex):
    return qp.prod(*[qp.PauliX(edge) for edge in torus.star(vertex)])

def plaquette_operator(torus, face):
    return qp.prod(*[qp.PauliZ(edge) for edge in torus.boundary(face)])

def state_prep(torus):
    touched = set() # edges already touched that cannot be used as control qubits
    for vertex in torus.vertices:
        star = torus.star(vertex)
        control = [edge for edge in star if edge not in touched]
        if control:
            qp.Hadamard(control[0])
            for edge in star:
                if edge != control[0]:
                    qp.CNOT([control[0], edge])
        touched.update(star)