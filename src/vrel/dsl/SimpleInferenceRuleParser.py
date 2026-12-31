import re

from vrel.core.constants import DISJUNCTION, UNIFICATION
from vrel.entity.Atom import Atom
from vrel.entity.Id import Id
from vrel.entity.InductionRule import InductionRule
from vrel.entity.Variable import ANONYMOUS, Variable
from vrel.entity.InferenceRule import InferenceRule


class SimpleInferenceRuleParser:

    re_token: re.Pattern
    re_identifier: re.Pattern
    re_variable: re.Pattern

    # the file that contains the rules; used in error messages
    path: str | None

    def __init__(self, path: str | None = None) -> None:
        self.path = path
        self.re_token = re.compile(
            "|".join(
                [
                    "->",
                    "=>",
                    "=",
                    "\\.",
                    ",",
                    ";",
                    ":-",
                    "\\(",
                    "\\)",
                    "\\d+\\.\\d+",
                    "\\d+",
                    "`\\w+:\\w+`",
                    "'(?:\\\\'|[^'\\n])*'",
                    '"(?:\\\\"|[^"\\n])*"',
                    "[A-Z]\\w*",
                    "\\w+",
                    "#.*",
                    "\\s+",
                ]
            )
        )
        self.re_identifier = re.compile("^\\w+$")
        self.re_variable = re.compile("^[A-Z]\\w*$")
        self.re_float = re.compile("^\\d+\\.\\d+$")
        self.re_int = re.compile("^\\d+$")

    def tokenize(self, text: str) -> tuple[list[str], list[int]]:
        """
        Returns the tokens, and the line number of each token. Leaves out whitespace and comments.
        """
        tokens = []
        lines = []
        pos = 0
        line = 1

        while pos < len(text):
            match = self.re_token.match(text, pos)
            if not match:
                rest_of_line = text[pos:].split("\n")[0]
                raise Exception(f"Unexpected character '{text[pos]}' {self.location(line)}: {rest_of_line}")
            pos = match.end()
            token = match.group()
            if not token.isspace() and token[0] != "#":
                tokens.append(token)
                lines.append(line)
            line += token.count("\n")

        return tokens, lines

    def location(self, line: int) -> str:
        if self.path is None:
            return f"on line {line}"
        return f"on line {line} of {self.path}"

    # last_output('list', E1), not_empty(E1)
    def parse_condition(self, text: str) -> list[Atom]:
        tokens, _ = self.tokenize(text)
        atoms, pos = self.parse_atoms(tokens, 0)

        if atoms is None or pos != len(tokens):
            raise Exception(f"Could not parse condition: {text}")

        return atoms

    def parse_rules(self, text: str) -> list[InferenceRule]:

        rules = []
        tokens, lines = self.tokenize(text)
        pos = 0

        while True:
            rule, new_pos = self.parse_rule(tokens, pos)
            if rule:
                rules.append(rule)
                pos = new_pos
            else:
                break

        # the place where the parser stops may be past the error, but the start of the rule is certain
        if pos != len(tokens):
            raise Exception(f"Syntax error in the rule that starts {self.location(lines[pos])}")

        return rules

    def parse_induction_rules(self, text: str) -> list[InductionRule]:

        rules = []
        tokens, lines = self.tokenize(text)
        pos = 0

        while True:
            rule, new_pos = self.parse_induction_rule(tokens, pos)
            if rule:
                self.check_conditions(rule, lines[pos])
                rules.append(rule)
                pos = new_pos
            else:
                break

        # the place where the parser stops may be past the error, but the start of the rule is certain
        if pos != len(tokens):
            raise Exception(f"Syntax error in the rule that starts {self.location(lines[pos])}")

        return rules

    def check_conditions(self, rule: InductionRule, line: int):
        """
        A condition inside a plan or goal would not be checked: plan(read(C1, E1, E2), guide(E2))
        """
        for atom in rule.antecedent + (rule.plan or []) + rule.consequent:
            if atom.predicate not in ["plan", "goal"]:
                continue
            # a plan or goal has a single atom as its content
            atom_count = 0
            for argument in atom.arguments:
                if isinstance(argument, list):
                    atom_count += len(argument)
            if atom_count > 1:
                raise Exception(
                    f"A condition can't be placed inside {atom.predicate}(), "
                    + f"in the rule that starts {self.location(line)}"
                )

    # father(X, Y) :- parent(X, Y), male(X).
    def parse_rule(self, tokens: list[str], pos: int):

        antecedent, new_pos = self.parse_simple_atom(tokens, pos)
        if not antecedent:
            return None, new_pos
        pos = new_pos

        consequents = []
        implies, new_pos = self.parse_token(tokens, pos)
        if implies == ":-":
            pos = new_pos
            consequents, new_pos = self.parse_atoms(tokens, pos)
            if not consequents:
                return None, new_pos
            pos = new_pos

        dot, new_pos = self.parse_token(tokens, pos)

        if not dot == ".":
            return None, new_pos
        pos = new_pos

        return InferenceRule(antecedent, consequents), pos

    # female(X), cow(X), young(X) => heifer(X).
    # near(E1, E2) => ask(E1, E1, F1) => know(E1, F1).
    # lost(C1, E1) -> plan(ask(C2, E1, E2, location(L1))) => goal(E1, know(C2, E1, location(L1))).
    def parse_induction_rule(self, tokens: list[str], pos: int):

        antecedents, new_pos = self.parse_atoms(tokens, pos)
        if not antecedents:
            return None, new_pos
        pos = new_pos

        arrow, new_pos = self.parse_token(tokens, pos)
        if arrow != "=>" and arrow != "->":
            return None, new_pos
        pos = new_pos

        consequents, new_pos = self.parse_atoms(tokens, pos)
        if not consequents:
            return None, new_pos
        pos = new_pos

        # a second arrow: the atoms in the middle are the plan
        plan = None
        second_arrow, new_pos = self.parse_token(tokens, pos)
        if second_arrow == "=>":
            pos = new_pos
            plan = consequents
            consequents, new_pos = self.parse_atoms(tokens, pos)
            if not consequents:
                return None, new_pos
            pos = new_pos

        dot, new_pos = self.parse_token(tokens, pos)
        if dot != ".":
            return None, new_pos
        pos = new_pos

        return InductionRule(antecedents, consequents, plan, arrow == "=>"), pos

    # ( parent(X, Y), parent(Y, Z) )
    # parent(X, Y), parent(Y, Z)
    # ( sibling(X, Y) ; ( brother(X, Y) ; sister(X, Y) )
    def parse_atoms(self, tokens: list[str], pos: int):
        atoms, new_pos = self.parse_grouped_atoms(tokens, pos)
        if atoms:
            pos = new_pos
            return atoms, pos

        atoms, new_pos = self.parse_ungrouped_atoms(tokens, pos)
        if atoms:
            pos = new_pos
            return atoms, pos

        return None, pos

    # parent(X, Y), parent(Y, Z)
    def parse_ungrouped_atoms(self, tokens: list[str], pos: int):
        atoms = []

        while True:
            new_pos = pos
            if len(atoms) > 0:
                comma, new_pos = self.parse_token(tokens, pos)

                if comma != ",":
                    break

            atom, new_pos = self.parse_atom(tokens, new_pos)
            if not atom:
                break

            pos = new_pos
            atoms.append(atom)

        return atoms if len(atoms) > 0 else None, pos

    # ( parent(X, Y), parent(Y, Z) )
    def parse_grouped_atoms(self, tokens: list[str], pos: int):
        open, new_pos = self.parse_token(tokens, pos)
        if open != "(":
            return None, new_pos
        pos = new_pos

        atoms, new_pos = self.parse_atoms(tokens, pos)
        if not atoms:
            return None, new_pos
        pos = new_pos

        open, new_pos = self.parse_token(tokens, pos)
        if open != ")":
            return None, new_pos
        pos = new_pos

        return atoms, pos

    # ( brother(X, Y) ; sister(X, Y)
    def parse_disjuncted_atom(self, tokens: list[str], pos: int):
        open, new_pos = self.parse_token(tokens, pos)
        if open != "(":
            return None, new_pos
        pos = new_pos

        disjuncts = []

        while True:

            atoms, new_pos = self.parse_atoms(tokens, pos)
            if not atoms:
                return None, new_pos
            pos = new_pos
            disjuncts.append(atoms)

            semicolon, new_pos = self.parse_token(tokens, pos)
            if semicolon != ";":
                break
            pos = new_pos

        open, new_pos = self.parse_token(tokens, pos)
        if open != ")":
            return None, new_pos
        pos = new_pos

        disjunction = Atom(DISJUNCTION, disjuncts)

        return disjunction, pos

    # parent(X, Y)
    # ( brother(X, Y) ; sister(X, Y) )
    # X = friend(A, B)
    def parse_atom(self, tokens: list[str], pos: int):

        atom, new_pos = self.parse_simple_atom_or_unification(tokens, pos)
        if atom:
            pos = new_pos
            return atom, pos

        atom, new_pos = self.parse_disjuncted_atom(tokens, pos)
        if atom:
            pos = new_pos
            return atom, pos

        return None, pos

    def parse_simple_atom_or_term(self, tokens: list[str], pos: int):
        """Note: returns the atom as a list of one"""

        atom, new_pos = self.parse_simple_atom(tokens, pos)
        if atom:
            pos = new_pos
            return [atom], pos

        term, new_pos = self.parse_term(tokens, pos, no_atoms=True)
        if term is not None:
            pos = new_pos
            return term, pos

        return None, pos

    # friend(A, B)
    # X = friend(A, B)
    # friend(A, B) = X
    # Y = X
    def parse_simple_atom_or_unification(self, tokens: list[str], pos: int):
        left, left_pos = self.parse_simple_atom_or_term(tokens, pos)
        if left is None:
            return None, pos

        equals, new_pos = self.parse_token(tokens, left_pos)
        if equals == "=":
            right, new_pos = self.parse_simple_atom_or_term(tokens, new_pos)
            if right is not None:
                return Atom(UNIFICATION, left, right), new_pos

        # not a unification: an atom can stand on its own, a term can't
        if isinstance(left, list):
            return left[0], left_pos

        return None, pos

    # parent(X, Y)
    def parse_simple_atom(self, tokens: list[str], pos: int):
        predicate, new_pos = self.parse_identifier(tokens, pos)
        if not predicate:
            return None, new_pos
        pos = new_pos

        open, new_pos = self.parse_token(tokens, pos)
        if open != "(":
            return None, new_pos
        pos = new_pos

        terms = []
        while True:

            term, new_pos = self.parse_term(tokens, pos)
            if term is None:
                break
            pos = new_pos
            terms.append(term)

            comma, new_pos = self.parse_token(tokens, pos)
            if comma != ",":
                break
            pos = new_pos

        open, new_pos = self.parse_token(tokens, pos)
        if open != ")":
            return None, new_pos
        pos = new_pos

        return Atom(predicate, *terms), pos

    # five_horses
    def parse_identifier(self, tokens: list[str], pos: int):
        token, new_pos = self.parse_token(tokens, pos)
        if not token:
            return None, new_pos

        if re.match(self.re_identifier, token):
            pos = new_pos
            return token, pos

        return None, new_pos

    def parse_term(self, tokens: list[str], pos: int, no_atoms=False):
        token, new_pos = self.parse_token(tokens, pos)
        if not token:
            return None, pos

        if token[0] == "'":
            pos = new_pos
            return token[1:-1].replace("\\'", "'"), pos

        if token[0] == '"':
            pos = new_pos
            return token[1:-1].replace('\\"', '"'), pos

        if token[0] == "`":
            pos = new_pos
            type, id = token[1:-1].split(":")
            return Id(id, type), pos

        if re.match(self.re_float, token):
            pos = new_pos
            return float(token), pos

        if re.match(self.re_int, token):
            pos = new_pos
            return int(token), pos

        if re.match(self.re_variable, token):
            pos = new_pos
            return Variable(token), pos

        # each `_` is a different variable, so its position is used as its name
        if token == ANONYMOUS:
            return Variable(f"_{pos}"), new_pos

        # a comma separates arguments, so several atoms in one argument need brackets
        # check_pronoun(E1, E2, (male(E2), owns(E2, Noun)))
        if not no_atoms:
            atoms, new_pos = self.parse_grouped_atoms(tokens, pos)
            if atoms is not None:
                pos = new_pos
                return atoms, pos

            atom, new_pos = self.parse_atom(tokens, pos)
            if atom is not None:
                pos = new_pos
                return [atom], pos

        return None, pos

    def parse_token(self, tokens: list[str], pos: int):
        if pos >= len(tokens):
            return None, pos

        return tokens[pos], pos + 1
