import matplotlib.pyplot as plt


def edge_endpoints(edge):
    """Endpoints (x, y) of an edge for drawing, with x = column and y = row.

    The second endpoint is NOT wrapped with the modulo: edges leaving the last
    column or row are drawn as segments sticking out of the lattice, which is
    the usual picture of a torus (opposite sides identified).
    """
    r, c = edge.vertex.row, edge.vertex.col
    if edge.direction == 'right':
        return (c, r), (c + 1, r)
    return (c, r), (c, r + 1)


def plot_torus(torus, star=None, face=None, highlight=None, ax=None):
    """Draw the lattice of a torus.

    star:      a Vertex whose star is drawn in blue (around the vertex itself)
    face:      a Face whose plaquette is filled in orange
    highlight: a list of Edge objects drawn in red (e.g. a string, later on)
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(5, 5))

    # plaquette: the unit square with the face's bottom-left corner
    if face is not None:
        r, c = face.vertex.row, face.vertex.col
        ax.fill([c, c + 1, c + 1, c], [r, r, r + 1, r + 1],
                color='tab:orange', alpha=0.35, zorder=0)

    # all edges of the lattice, in light grey
    for edge in torus.edges:
        (x0, y0), (x1, y1) = edge_endpoints(edge)
        ax.plot([x0, x1], [y0, y1], color='lightgray', linewidth=2, zorder=1)

    # star: the four arms around the vertex (they may stick out of the lattice)
    if star is not None:
        r, c = star.row, star.col
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            ax.plot([c, c + dx], [r, r + dy], color='tab:blue', linewidth=4, zorder=2)

    # extra edges to highlight, in red
    if highlight is not None:
        for edge in highlight:
            (x0, y0), (x1, y1) = edge_endpoints(edge)
            ax.plot([x0, x1], [y0, y1], color='tab:red', linewidth=4, zorder=3)

    # vertices
    xs = [v.col for v in torus.vertices]
    ys = [v.row for v in torus.vertices]
    ax.scatter(xs, ys, color='black', zorder=4)

    ax.set_aspect('equal')
    ax.set_xticks(range(-1, torus.width + 2))
    ax.set_yticks(range(-1, torus.height + 2))
    ax.set_xlabel('col')
    ax.set_ylabel('row')
    return ax