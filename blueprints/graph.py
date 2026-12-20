from collections import defaultdict, deque
from flask import Blueprint, flash, redirect, render_template, request, session, url_for

graph_bp = Blueprint("graph", __name__, url_prefix="/graph")


class Vertex:
    """Represents a vertex in a directed weighted graph."""

    def __init__(self, key):
        self.id = str(key)
        self.connectedTo = {}

    def addNeighbor(self, nbr, weight=0):
        self.connectedTo[nbr] = weight

    def __str__(self):
        return f"{self.id} connectedTo: {[x.id for x in self.connectedTo]}"

    def getConnections(self):
        return self.connectedTo.keys()

    def getId(self):
        return self.id

    def getWeight(self, nbr):
        return self.connectedTo[nbr]


class Graph:
    """Adjacency-list graph implementation using Vertex objects."""

    def __init__(self):
        self.vertList = {}
        self.numVertices = 0

    def addVertex(self, key):
        key = str(key)
        if key in self.vertList:
            return self.vertList[key]
        self.numVertices += 1
        new_vertex = Vertex(key)
        self.vertList[key] = new_vertex
        return new_vertex

    def getVertex(self, n):
        return self.vertList.get(str(n))

    def __contains__(self, n):
        return str(n) in self.vertList

    def addEdge(self, f, t, weight=0):
        f, t = str(f), str(t)
        if f not in self.vertList:
            self.addVertex(f)
        if t not in self.vertList:
            self.addVertex(t)
        self.vertList[f].addNeighbor(self.vertList[t], weight)

    def getVertices(self):
        return list(self.vertList.keys())

    def __iter__(self):
        return iter(self.vertList.values())


def generate_edges(graph_dict):
    """Return a list of (node, neighbour) tuples from an adjacency dictionary."""
    edges = []
    for node, neighbors in graph_dict.items():
        for neighbor in neighbors:
            edges.append((node, neighbor))
    return edges


def _default_class_state():
    """Build the default weighted directed graph from the OOP class sample."""
    g = Graph()
    for i in range(6):
        g.addVertex(i)

    sample_edges = [
        (0, 1, 5),
        (0, 5, 2),
        (1, 2, 4),
        (2, 3, 9),
        (3, 4, 7),
        (3, 5, 3),
        (4, 0, 1),
        (5, 4, 8),
        (5, 2, 1),
    ]
    for src, dst, weight in sample_edges:
        g.addEdge(src, dst, weight)

    adj_dict = defaultdict(list)
    weights = {}
    for vertex in g:
        key = vertex.getId()
        adj_dict[key] = []
        for neighbor in vertex.getConnections():
            nbr_id = neighbor.getId()
            adj_dict[key].append(nbr_id)
            weights[f"{key}->{nbr_id}"] = vertex.getWeight(neighbor)

    return {
        "mode": "directed_weighted",
        "vertices": g.getVertices(),
        "adj": dict(adj_dict),
        "weights": weights,
    }


def _default_dict_state():
    """Build the default adjacency dictionary using defaultdict."""
    graph = defaultdict(list)
    pairs = [
        ("a", "c"),
        ("b", "c"),
        ("b", "e"),
        ("c", "d"),
        ("c", "e"),
        ("c", "a"),
        ("c", "b"),
        ("e", "b"),
        ("d", "c"),
        ("e", "c"),
    ]
    for u, v in pairs:
        if v not in graph[u]:
            graph[u].append(v)
    graph["f"] = []

    vertices = sorted(
        set(list(graph.keys()) + [nbr for neighbors in graph.values() for nbr in neighbors])
    )
    return {
        "mode": "dict_defaultdict",
        "vertices": vertices,
        "adj": dict(graph),
        "weights": {},
    }


def _get_state():
    """Retrieve or initialize the graph state stored in the Flask session."""
    state = session.get("graph_state")
    if not state:
        state = _default_class_state()
        session["graph_state"] = state
    return state


def _bfs(adj, start):
    """Perform Breadth-First Search starting from start."""
    if start not in adj:
        return []
    visited = {start}
    order = []
    queue = deque([start])
    while queue:
        curr = queue.popleft()
        order.append(curr)
        for neighbor in adj.get(curr, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return order


def _dfs(adj, start):
    """Perform Depth-First Search starting from start."""
    if start not in adj:
        return []
    visited = set()
    order = []

    def visit(node):
        visited.add(node)
        order.append(node)
        for neighbor in adj.get(node, []):
            if neighbor not in visited:
                visit(neighbor)

    visit(start)
    return order


@graph_bp.route("/", methods=["GET", "POST"])
def graph_view():
    """Render the interactive Graph visualizer and process graph mutations."""
    state = _get_state()
    traversal_result = None
    traversal_type = None
    start_node = ""

    if request.method == "POST":
        action = request.form.get("action", "")

        if action == "add_vertex":
            vertex = request.form.get("vertex", "").strip()
            if not vertex:
                flash("Please enter a vertex ID.", "error")
            elif vertex in state["vertices"]:
                flash(f"Vertex '{vertex}' already exists.", "info")
            else:
                state["vertices"].append(vertex)
                state["adj"].setdefault(vertex, [])
                flash(f"Added vertex '{vertex}'.", "success")

        elif action == "add_edge":
            src = request.form.get("src", "").strip()
            dst = request.form.get("dst", "").strip()
            weight_raw = request.form.get("weight", "0").strip()
            if not src or not dst:
                flash("Source and destination vertices are required.", "error")
            else:
                try:
                    weight = int(weight_raw) if weight_raw != "" else 0
                except ValueError:
                    weight = 0

                for node in (src, dst):
                    if node not in state["vertices"]:
                        state["vertices"].append(node)
                    state["adj"].setdefault(node, [])

                if dst not in state["adj"][src]:
                    state["adj"][src].append(dst)
                state["weights"][f"{src}->{dst}"] = weight
                flash(f"Added edge {src} -> {dst} (weight: {weight}).", "success")

        elif action == "traverse":
            start_node = request.form.get("start_vertex", "").strip()
            traversal_type = request.form.get("traversal_type", "BFS")
            if start_node not in state["adj"]:
                flash(f"Start vertex '{start_node}' was not found.", "error")
            else:
                order = (
                    _bfs(state["adj"], start_node)
                    if traversal_type == "BFS"
                    else _dfs(state["adj"], start_node)
                )
                traversal_result = " -> ".join(order)

        elif action == "load_class_sample":
            state = _default_class_state()
            flash("Loaded Module 9 OOP class sample (0-5 weighted directed).", "success")

        elif action == "load_dict_sample":
            state = _default_dict_state()
            flash("Loaded Module 9 dictionary/defaultdict sample (a-f).", "success")

        elif action == "clear":
            state = {"mode": "custom", "vertices": [], "adj": {}, "weights": {}}
            flash("Cleared the graph.", "info")

        session["graph_state"] = state
        if action != "traverse":
            return redirect(url_for("graph.graph_view"))

    edges_list = [
        {"from": u, "to": v, "weight": state["weights"].get(f"{u}->{v}", 0)}
        for u, v in generate_edges(state["adj"])
    ]

    return render_template(
        "graph.html",
        vertices=state["vertices"],
        adj=state["adj"],
        edges=edges_list,
        mode=state["mode"],
        traversal_result=traversal_result,
        traversal_type=traversal_type,
        start_node=start_node,
    )