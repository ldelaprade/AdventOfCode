from collections import Counter
from copy import deepcopy
from pydoc import text
import re
from pathlib import Path
from functools import partial


class NodesMap:
    def __init__(self, raw_nodes):
        # Initialize the reference nodes dictionary
        self._ref_nodes = {}
        for raw_node in raw_nodes:
            from_node, to_nodes = raw_node.split("-")
            to_nodes = to_nodes.split(",")
            self.add_connection(True, from_node, to_nodes)
        
        print(self._ref_nodes)
        
        # Initialize the working nodes dictionary as a deep copy of the reference nodes.
        self._nodes = {}
        # After populating self._ref_nodes, create a deep copy for self._nodes:
        self._nodes = deepcopy(self._ref_nodes)

        # so we can remove nodes until we find the central node
        # 4--9--2
        # |  |  |
        # 1--6--5
        # |  |  |
        # 3--8--7
        self._central_node = None
        while len(self._nodes) > 1:
            # Nodes are supposed to be arranged as a square figure meaning that progressively 
            # removing nodes with less than 3 connections will eventually leave the central node
            # find next nodes with less than 3 connections and remove it from the graph map
            candidates = [node for node, connections in self._nodes.items() if len(connections) < 3]
            if not candidates:
                break
            for candidate in candidates:
                for connected_node in self._nodes[candidate]:
                    self._nodes[connected_node].remove(candidate)
                del self._nodes[candidate]

        if self._nodes:
            self._central_node = next(iter(self._nodes))
            print("Central node found:", self._central_node)
        else:
            print("Central node not found.")


        # Initialize again the working nodes dictionary as a deep copy of the reference nodes.
        self._nodes = {}
        # After populating self._ref_nodes, create a deep copy for self._nodes:
        self._nodes = deepcopy(self._ref_nodes)
        self._square_length = int(len(self._ref_nodes) ** 0.5)
        print("Square length:", self._square_length)

        # Let's create a grid with coordinate filled with node labels
        # Place the central node at the center of the grid
        center = self._square_length // 2
        self._nodes_coordinates = {(center, center): self._central_node}
        print("Central node placed at:", (center, center))

        current_coordinates = (center, center)
        # while self._nodes:
        #     node = self._nodes_coordinates[current_coordinates]
        #     print("Current node:", node, "at coordinates:", current_coordinates)
        #     above_coordinates = (current_coordinates[0], current_coordinates[1] - 1)
        #     print("Current node:", node, "at coordinates:", current_coordinates)
        #     print("Above coordinates:", above_coordinates)

        #     north_coordinates = (above_coordinates[0], above_coordinates[1] - 1)
        #     east_coordinates = (above_coordinates[0] + 1, above_coordinates[1])
        #     south_coordinates = (above_coordinates[0], above_coordinates[1] + 1)
        #     west_coordinates = (above_coordinates[0] - 1, above_coordinates[1])

        #     surroundings = {
        #         "north": self._nodes_coordinates.get(north_coordinates),
        #         "east": self._nodes_coordinates.get(east_coordinates),
        #         "south": self._nodes_coordinates.get(south_coordinates),
        #         "west": self._nodes_coordinates.get(west_coordinates)
        #     }

        #     node = self.find_matching_node_for_north_of(node, above_coordinates, surroundings)
                

    def find_matching_node_for_north_of(self, node, above_coordinates, surroundings_constraints):
        # Implement the logic to find a matching node for the north of the current node
        print("Finding matching node for north of:", node)
        print("Above coordinates:", above_coordinates)
        print("Surroundings:", surroundings_constraints)

        # there's already a value set at the above coordinates, so no need to find a new node
        if self._nodes_coordinates.get(above_coordinates):
            return None
        
        # loop on linked nodes to find a suitable node for the north position
        for linked_node in self._nodes[node]:
            # Check if the linked node satisfies the surroundings constraints
            # there are no constraints yet
            if all(surroundings_constraints[direction] is None for direction in ["north", "east", "south", "west"]):
                return linked_node

            north_constraints = surroundings_constraints["north"]


        return None

    def get_square_length(self):
        return self._square_length

    def get_nodes(self, ref=False):
        if( ref ):
            return self._ref_nodes
        return self._nodes

    def add_connection(self, ref, from_node, to_nodes):
        for to_node in to_nodes:
            if to_node not in self.get_nodes(ref):
                self.get_nodes(ref)[to_node] = set()
            self.get_nodes(ref)[to_node].update([from_node])
        if from_node not in self.get_nodes(ref):
            self.get_nodes(ref)[from_node] = set()
        self.get_nodes(ref)[from_node].update(to_nodes)


if __name__ == "__main__":
    input_file = Path(__file__).parent / "data2026" / "input06.txt"

    # Stop with a useful message if the personal puzzle input has not been saved
    # at the expected location.
    if not input_file.exists():
        raise SystemExit(
            f"Input file not found: {input_file}\n"
            "Download your Advent of Code input and save it as "
            "data2026/input06.txt next to this script."
        )

    # Read the whole input file as text, decoding its bytes as UTF-8.
    nodes = input_file.read_text(encoding="utf-8").splitlines()
    print(nodes)

    # PART 1: 
    print("PART 1 : ")
    nodesMap = NodesMap(nodes)
    print("Central node:", nodesMap._central_node)


    # PART 2: 
    print("PART 2 : ")


#------------------------------------------------------------------
#
#             Unit tests 
#
#------------------------------------------------------------------

import unittest


class MinimalCostTests(unittest.TestCase):

    def setUp(self):
        self._nodes = (
            "7-8\n"
            "6-9,8\n"
            "1-4,6\n"
            "5-7,6,2\n"
            "9-2,4\n"
            "3-1\n"
            "8-3\n"
        )
        self._nodesMap = NodesMap(self._nodes.splitlines())

    def test_nodes_count(self):
        print("test_nodes_count")
        self.assertEqual(len(self._nodesMap.get_nodes(True)), 9)
        print("Nodes count test passed.")
        

    def test_nodes_central(self):
        print("test_nodes_central")
        self.assertEqual(self._nodesMap._central_node, "6")
        print("Central node test passed.")
        