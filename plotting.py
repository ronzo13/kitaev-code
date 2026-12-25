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

def dual_endpoints(edge):
    """Endpoints (x, y) of the dual edge: the segment that crosses `edge` and
    joins the centers of the two faces sharing it. Not wrapped, as above."""
    r, c = edge.vertex.row, edge.vertex.col
    if edge.direction == 'right':
        return (c + 0.5, r - 0.5), (c + 0.5, r + 0.5)
    return (c - 0.5, r + 0.5), (c + 0.5, r + 0.5)


def plot_excitations(torus, A, B, z_edges=(), x_edges=(), ax=None):
    """Draw the quasiparticles and the strings that connect them.

    A, B:    expectation values of the star and plaquette operators, in the
            order of torus.vertices and torus.faces
    z_edges: edges where sigma^z acts (blue string, along the lattice)
    x_edges: edges where sigma^x acts (orange string, across the edges)

    A particle is drawn wherever the expectation value is -1. When a string
    crosses the border, an empty marker on the other side shows the same
    particle again (opposite sides are identified).
    """
    ax = plot_torus(torus, ax=ax)

    charges = [(v.col, v.row) for v, a in zip(torus.vertices, A) if a < 0]
    vortices = [(f.vertex.col + 0.5, f.vertex.row + 0.5)
                for f, b in zip(torus.faces, B) if b < 0]

    z_segments = [edge_endpoints(edge) for edge in z_edges]
    x_segments = [dual_endpoints(edge) for edge in x_edges]

    for segments, particles, color, marker, string_name, particle_name in [
        (z_segments, charges, 'tab:blue', 'o', r'$\sigma^z$ string', 'electric charge'),
        (x_segments, vortices, 'tab:orange', 's', r'$\sigma^x$ string', 'magnetic vortex'),
    ]:
        # strings
        for i, ((x0, y0), (x1, y1)) in enumerate(segments):
            ax.plot([x0, x1], [y0, y1], color=color, linewidth=4, zorder=3,
                    label=string_name if i == 0 else None)

        # particles
        if particles:
            xs, ys = zip(*particles)
            ax.scatter(xs, ys, s=220, color=color, marker=marker,
                    edgecolor='black', zorder=5, label=particle_name)

        # copies of the particles on the opposite side of the drawing
        for x, y in {point for segment in segments for point in segment}:
            wrapped = (x % torus.width, y % torus.height)
            if wrapped != (x, y) and wrapped in particles:
                ax.scatter(x, y, s=220, facecolor='white', marker=marker,
                        edgecolor=color, linewidth=2, zorder=5)

    # same frame for every picture, so that they can be compared
    ax.set_xlim(-0.8, torus.width + 0.3)
    ax.set_ylim(-0.8, torus.height + 0.3)

    if z_segments or x_segments or charges or vortices:
        ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.12), ncol=2,
                frameon=False, markerscale=0.6)
    return ax