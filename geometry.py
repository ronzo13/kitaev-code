from itertools import product
from dataclasses import dataclass

DIRECTIONS = ('right', 'up')

@dataclass(frozen=True)
class Vertex:
    row : int
    col : int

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
    
    def path(self, start_vertex, steps):
        position = start_vertex
        edges = []
        for step in steps:
            if step == 'up':
                edges.append(Edge(position, step))
                position = self.vertex_shift(position, 1, 0)
            elif step == 'down':
                position = self.vertex_shift(position, -1, 0)
                edges.append(Edge(position, 'up'))
            elif step == 'left':
                position = self.vertex_shift(position, 0, -1)
                edges.append(Edge(position, 'right'))
            elif step == 'right':
                edges.append(Edge(position, step))
                position = self.vertex_shift(position, 0, 1)
            else:
                raise ValueError(f"step NOT valid: {step!r}, steps allowed: 'up', 'down', 'left', 'right'")
        return edges

    def dual_path(self, start_face, steps):
        position = start_face.vertex
        edges = []
        for step in steps:
            edge_down, edge_left, edge_right, edge_up = self.boundary(Face(position))
            if step == 'up':
                edges.append(edge_up)
                position = self.vertex_shift(position, 1, 0)
            elif step == 'down':
                edges.append(edge_down)
                position = self.vertex_shift(position, -1, 0)
            elif step == 'left':
                edges.append(edge_left)
                position = self.vertex_shift(position, 0, -1)
            elif step == 'right':
                edges.append(edge_right)
                position = self.vertex_shift(position, 0, 1)
            else:
                raise ValueError(f"step NOT valid: {step!r}, steps allowed: 'up', 'down', 'left', 'right'")
        return edges