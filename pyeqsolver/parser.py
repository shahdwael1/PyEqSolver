import re

from pyeqsolver.exceptions import InvalidFileFormatException

NUMBER = r'(?:\d+(?:\.\d+)?|\.\d+)'
VARIABLE = r'[a-zA-Z_]\w*'
VARIABLE_TERM = rf'(?:{NUMBER}\s*\*?\s*)?{VARIABLE}'
ANY_TERM = rf'(?:{VARIABLE_TERM}|{NUMBER})'


def _expression(term: str) -> str:
    """Build a pattern for terms joined by + or -."""
    return rf'\s*[+-]?\s*{term}(?:\s*[+-]\s*{term})*\s*'


class EquationParser:

    def __init__(self, file_path: str, free_form: bool = False) -> None:
        """Store the file path and whether free-form equations are allowed."""
        self.file_path = file_path
        self.free_form = free_form

    def parse(self) -> tuple[list[list[float]], list[str]]:
        """Read the file and return the augmented matrix and variable names."""
        equations = []
        variables = []

        with open(self.file_path, 'r') as file:
            for line_number, line in enumerate(file, start=1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue

                self._validate_line(line, line_number)
                coefficients, constant = self._parse_line(line)

                if not coefficients:
                    self._fail(line_number, line, "no variables")

                equations.append((coefficients, constant))

                for variable in coefficients:
                    if variable not in variables:
                        variables.append(variable)

        if not equations:
            raise InvalidFileFormatException(message="The file contains no equations")

        matrix = []
        for coefficients, constant in equations:
            row = [coefficients.get(variable, 0.0) for variable in variables]
            row.append(constant)
            matrix.append(row)

        return matrix, variables

    def _parse_side(self, side: str) -> tuple[dict[str, float], float]:
        """Return the variable coefficients and constant total of one side."""
        side = side.replace(" ", "")
        pattern = rf'([+-]?)(?:({NUMBER})?\*?({VARIABLE})|({NUMBER}))'

        coefficients = {}
        constant = 0.0

        for sign, coefficient, variable, number in re.findall(pattern, side):
            factor = -1.0 if sign == "-" else 1.0

            if variable:
                value = factor * float(coefficient or 1)
                coefficients[variable] = coefficients.get(variable, 0.0) + value
            else:
                constant += factor * float(number)

        return coefficients, constant

    def _parse_line(self, line: str) -> tuple[dict[str, float], float]:
        """Move variables to the left side and constants to the right side."""
        left, right = line.split("=")

        coefficients, left_constant = self._parse_side(left)
        right_coefficients, right_constant = self._parse_side(right)

        for variable, value in right_coefficients.items():
            coefficients[variable] = coefficients.get(variable, 0.0) - value

        return coefficients, right_constant - left_constant

    def _validate_line(self, line: str, line_number: int) -> None:
        """Raise InvalidFileFormatException if the line is invalid."""
        if line.count("=") != 1:
            reason = "missing '='" if "=" not in line else "more than one '='"
            self._fail(line_number, line, reason)

        left, right = line.split("=")

        if not left.strip() or not right.strip():
            self._fail(line_number, line, "empty side")

        if re.search(r'[^a-zA-Z0-9_+\-.*= ]', line):
            self._fail(line_number, line, "unsupported character")

        if self.free_form:
            left_pattern = right_pattern = _expression(ANY_TERM)
        else:
            left_pattern = _expression(VARIABLE_TERM)
            right_pattern = rf'\s*[+-]?\s*{NUMBER}\s*'

        if not re.fullmatch(left_pattern, left):
            self._fail(line_number, line, "invalid left side")

        if not re.fullmatch(right_pattern, right):
            self._fail(line_number, line, "invalid right side")

    def _fail(self, line_number: int, line: str, reason: str) -> None:
        """Raise a format error that names the line and the reason."""
        raise InvalidFileFormatException(
            message=f'Line {line_number}: {reason} in "{line}"'
        )














    