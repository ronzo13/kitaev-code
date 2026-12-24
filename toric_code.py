import pennylane as qp
import geometry as gm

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
