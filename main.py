import argparse
import sys

from pyeqsolver import EquationParser, GaussianSolver, JSONExporter
from pyeqsolver.exceptions import PyEqSolverError


def main():

    arg_parser = argparse.ArgumentParser(
    description="Solve a system of linear equations."
    )

    arg_parser.add_argument(
        "input",
        nargs="?",
        default="data/input_equations.txt",
        help="Path to the input equations file."
    )

    arg_parser.add_argument(
        "-o", "--output",
        default="data/solution.json",
        help="Path to the output JSON file."
    )

    arg_parser.add_argument(
        "--free-form",
        action="store_true",
        help="Enable free-form equations."
    )

    args = arg_parser.parse_args()

    input_path = args.input
    output_path = args.output

    exporter = JSONExporter(output_path)

    try:
        # 1. Parse equations
        parser = EquationParser(input_path,free_form=args.free_form)
        matrix, variables = parser.parse()

        # 2. Solve the system
        solver = GaussianSolver(matrix, variables)
        solutions = solver.solve()

        # 3. Get metadata
        metadata = solver.get_metadata()

        # 4. Export the solution
        exporter.save(solutions, metadata)

        print(f"Solved. Results written to {output_path}")

    except (PyEqSolverError, FileNotFoundError) as error:

        exporter.save_error(error)

        print(f"Could not solve the system: {error}")

        sys.exit(1)


if __name__ == "__main__":
    main()