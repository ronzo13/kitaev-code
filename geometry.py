from itertools import product
from dataclasses import dataclass

@dataclass(frozen=True)
class Vertex:
    row : int
    col : int

DIRECTIONS = ('right', 'up')

@dataclass(frozen=True)
class Edge:
    """An edge of the lattice, i.e. one qubit of the toric code.
    Each edge is labeled by the vertex it starts from and by its direction,
    which is either 'right' or 'up':
    - 'right': from (row, col) to (row, col + 1)
    - 'up':    from (row, col) to (row + 1, col)
    Coordinates are taken modulo the lattice size (periodic boundary conditions).
    Only 'right' and 'up' are used on purpose. Every edge has two endpoints,
    and always choosing the bottom/left one as the starting vertex gives each
    edge exactly one label. Allowing 'left' or 'down' as well would give the
    same physical edge two different labels.
    """
    vertex : Vertex
    direction : str
    
    def __post_init__(self):
        if self.direction not in DIRECTIONS:
            raise ValueError(f"direction NOT valid: {self.direction!r}, direction allowed: {DIRECTIONS}")
    
    def __str__(self):
        return f"{self.direction} ({self.vertex.row},{self.vertex.col})"

@dataclass(frozen=True)
class Face:
    """Defines a face with respect to its bottom left vertex
    """
    vertex : Vertex

class Torus:
    def __init__(self, height, width):
        self.height = height
        self.width = width
        self.vertices = [Vertex(i,j) for i, j in product(range(height), range(width))]
        self.edges = [Edge(v, d) for v, d in product(self.vertices, ['right', 'up'])]
        self.faces = [Face(v) for v in self.vertices]
        
    def vertex_shift(self, vertex, drow, dcol):
        return Vertex((vertex.row + drow) % self.height, (vertex.col + dcol) % self.width)
    
    def star(self, vertex):
        edge_right = Edge(vertex, 'right')
        edge_up = Edge(vertex, 'up')
        edge_left = Edge(self.vertex_shift(vertex, 0, -1), 'right')
        edge_down = Edge(self.vertex_shift(vertex, -1, 0), 'up')
        return [edge_down, edge_left, edge_right, edge_up]
    
    def boundary(self, face):
        edge_down = Edge(face.vertex, 'right')
        edge_left = Edge(face.vertex, 'up')
        edge_up = Edge(self.vertex_shift(face.vertex, 1, 0), 'right')
        edge_right = Edge(self.vertex_shift(face.vertex, 0, 1), 'up')
        return [edge_down, edge_left, edge_right, edge_up]