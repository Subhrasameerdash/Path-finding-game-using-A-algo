# A\* Pathfinding Visualization

This project provides an interactive visualization of the A\* pathfinding algorithm using Pygame. It allows users to place a start and end point, add obstacles, and watch the algorithm find the shortest path. Two versions are included: a simple implementation and an advanced one with more features.

## Algorithm Used: A\*

A* (pronounced "A-star") is a widely used pathfinding and graph traversal algorithm. It is known for its performance and accuracy. The core idea of A* is to find the path with the smallest cost (shortest distance) between a start and end node.

It works by maintaining two lists:

- **Open Set**: The set of nodes to be evaluated.
- **Closed Set**: The set of nodes already evaluated.

For each node, A\* calculates a value `f(n)`:

`f(n) = g(n) + h(n)`

Where:

- `g(n)` is the cost of the path from the start node to node `n`.
- `h(n)` is the heuristic, which is the estimated cost from node `n` to the end node. A common heuristic is the Euclidean or Manhattan distance.

The algorithm repeatedly selects the node with the lowest `f(n)` value from the open set and explores its neighbors. It continues until it reaches the end node or has explored all possible paths.

---

## Simple Pathfinding Visualization

`simple_pathfinding.py` is a basic implementation of the A\* visualizer.

### Features:

- Create and remove obstacles by clicking on the grid.
- Set the start and end points.
- Run the A\* algorithm by pressing the `SPACE` bar.
- Toggle between allowing and disallowing diagonal movement.
- Clear the grid to start over.

### Recording:

![Simple Pathfinding Demo](simple_pathfinder.mp4)

### How to Run:

```bash
python simple_pathfinding.py
```

---

## Advanced Pathfinding Visualization

`advanced_pathfinding.py` extends the simple version with more features for a more comprehensive experience.

### Features:

- All features from the simple version.
- **Maze Generation**: Automatically generate complex obstacle patterns:
  - Random Maze
  - Wall Maze
  - Spiral Maze
- **Speed Control**: Adjust the speed of the visualization.
- **Toggle Visualization**: Run the algorithm instantly without visualization to see the result faster.
- Enhanced UI with more information and better controls.

### Recording:

![Advanced Pathfinding Demo](advanced_pathfinding_rec.mp4)

### How to Run:

```bash
python advanced_pathfinding.py
```

---

## License

This project is released under the MIT License. See the `LICENSE` file for details.
