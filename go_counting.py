
class Board:
    """Count territories of each player in a Go game

    Args:
        board (list[str]): A two-dimensional Go board
    """

    # Public constants for callers/tests
    # Exported at module level below as well for convenience
    def __init__(self, board):
        self._rows = list(board)
        self._height = len(self._rows)
        self._width = len(self._rows[0]) if self._height > 0 else 0
        # Ensure the board is rectangular for safe indexing
        for index, row in enumerate(self._rows):
            if len(row) != self._width:
                raise ValueError(
                    f"Board is not rectangular at row {index}: expected width {self._width}, got {len(row)}"
                )

    def territory(self, x, y):
        """Find the owner and the territories given a coordinate on
           the board

        Args:
            x (int): Column on the board
            y (int): Row on the board

        Returns:
            (str, set): A tuple, the first element being the owner
                        of that area.  One of "W", "B", "".  The
                        second being a set of coordinates, representing
                        the owner's territories.
        """
        if not self._is_in_bounds(x, y):
            raise ValueError("Invalid coordinate")

        cell_value = self._cell(x, y)
        if cell_value in (BLACK, WHITE):
            return NONE, set()

        if cell_value != " ":
            # Treat any non-space and non-stone as non-territory
            return NONE, set()

        region_cells, bordering_stones = self._flood_fill_region(x, y)

        if bordering_stones == {BLACK}:
            owner = BLACK
        elif bordering_stones == {WHITE}:
            owner = WHITE
        else:
            owner = NONE

        return owner, region_cells

    def territories(self):
        """Find the owners and the territories of the whole board

        Args:
            none

        Returns:
            dict(str, set): A dictionary whose key being the owner
                        , i.e. "W", "B", "".  The value being a set
                        of coordinates owned by the owner.
        """
        results = {BLACK: set(), WHITE: set(), NONE: set()}
        visited = set()

        for y in range(self._height):
            for x in range(self._width):
                if (x, y) in visited:
                    continue
                value = self._cell(x, y)
                if value != " ":
                    continue

                region_cells, bordering_stones = self._flood_fill_region(x, y, visited)

                if bordering_stones == {BLACK}:
                    owner = BLACK
                elif bordering_stones == {WHITE}:
                    owner = WHITE
                else:
                    owner = NONE

                results[owner].update(region_cells)

        return results

    # Internal helpers
    def _is_in_bounds(self, x, y):
        return 0 <= x < self._width and 0 <= y < self._height

    def _cell(self, x, y):
        return self._rows[y][x]

    def _neighbors(self, x, y):
        if x - 1 >= 0:
            yield x - 1, y
        if x + 1 < self._width:
            yield x + 1, y
        if y - 1 >= 0:
            yield x, y - 1
        if y + 1 < self._height:
            yield x, y + 1

    def _flood_fill_region(self, start_x, start_y, visited=None):
        if visited is None:
            visited = set()

        queue = [(start_x, start_y)]
        region_cells = set()
        bordering_stones = set()

        while queue:
            current_x, current_y = queue.pop()
            if (current_x, current_y) in visited:
                continue
            visited.add((current_x, current_y))

            if self._cell(current_x, current_y) != " ":
                # If somehow queued a non-empty, just skip
                continue

            region_cells.add((current_x, current_y))

            for neighbor_x, neighbor_y in self._neighbors(current_x, current_y):
                neighbor_value = self._cell(neighbor_x, neighbor_y)
                if neighbor_value == " ":
                    if (neighbor_x, neighbor_y) not in visited:
                        queue.append((neighbor_x, neighbor_y))
                elif neighbor_value in (BLACK, WHITE):
                    bordering_stones.add(neighbor_value)

        return region_cells, bordering_stones


# Module-level constants expected by tests
WHITE = "W"
BLACK = "B"
NONE = ""
