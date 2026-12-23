import pennylane as qp
import geometry as gm

def star_operator(torus, vertex):
    return qp.prod(*[qp.PauliX(edge) for edge in torus.star(vertex)])

def plaquette_operator(torus, face):
    return qp.prod(*[qp.PauliZ(edge) for edge in torus.boundary(face)])

