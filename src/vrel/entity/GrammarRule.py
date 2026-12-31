from __future__ import annotations
import copy
from typing import Callable
from vrel.core.constants import POS_TYPE_RELATION, POS_TYPE_WORD_FORM, SYN_FUNCTION_SUBJECT
from vrel.entity.Atom import Atom
from vrel.entity.BasicReference import BasicReference
from vrel.entity.RuleConstituent import RuleConstituent
from vrel.entity.Variable import Variable


class GrammarRule:

    antecedent: RuleConstituent
    consequents: list[RuleConstituent]
    # read rules: the semantics of the phrase
    sem: Callable | None
    # write rules: the rule is only used if these atoms succeed
    condition: list[Atom] | None
    # reference
    ref: BasicReference | None
    # combine consequent results using Python code
    combine: Callable
    # implement the format category of the rule using Python
    format: Callable
    # postprocess the node result using Python code
    post: Callable
    # rewrite the phrase per element of this list variable
    list_element: Variable | None
    # combination function for list elements
    list_combine: Callable | None
    # make this rule more important than similar rules
    boost: int

    hash: int

    def __init__(
        self,
        antecedent: RuleConstituent,
        consequents: list[RuleConstituent],
        sem: Callable | None = None,
        condition: list[Atom] | None = None,
        ref: BasicReference = None,
        format: Callable = None,
        combine: Callable = None,
        post: Callable = None,
        list_element: Variable | None = None,
        list_combine: Callable | None = None,
        boost: int = 0,
    ) -> None:
        self.antecedent = antecedent
        self.consequents = consequents
        self.sem = sem
        self.condition = condition
        self.ref = ref
        self.format = format
        self.combine = combine
        self.post = post
        self.list_element = list_element
        self.list_combine = list_combine
        self.boost = boost

        self.hash = self.calculate_hash()

    def calculate_hash(self) -> int:
        h = [c.hash for c in self.consequents] + [self.antecedent.hash]
        return hash(tuple(h))

    def starts_clause(self) -> bool:
        """
        A rule that names a subject, expressed or implied, forms a clause
        """
        if SYN_FUNCTION_SUBJECT in self.antecedent.implied_syntactic_functions:
            return True

        for consequent in self.consequents:
            if consequent.syntactic_function == SYN_FUNCTION_SUBJECT:
                return True

        return False

    def copy(self) -> GrammarRule:
        return copy.copy(self)

    def with_antecedent(self, antecedent: RuleConstituent) -> GrammarRule:
        r = self.copy()
        r.antecedent = antecedent
        r.hash = r.calculate_hash()
        return r

    def with_consequents(self, consequents: list[RuleConstituent]) -> GrammarRule:
        r = self.copy()
        r.consequents = consequents
        r.hash = r.calculate_hash()
        return r

    def with_ref(self, ref: BasicReference | None) -> GrammarRule:
        r = self.copy()
        r.ref = ref
        return r

    def equals(self, other_rule) -> bool:

        if not self.antecedent.equals(other_rule.antecedent):
            return False

        if len(self.consequents) != len(other_rule.consequents):
            return False

        for i, consequent in enumerate(self.consequents):
            if not consequent.equals(other_rule.consequents[i]):
                return False

        return True

    def __str__(self):

        s = str(self.antecedent) + " -> "

        sep = ""
        for i in range(len(self.consequents)):
            if self.consequents[i].position_type == POS_TYPE_RELATION:
                s += sep + str(self.consequents[i])
            elif self.consequents[i].position_type == POS_TYPE_WORD_FORM:
                s += sep + "'" + self.consequents[i].predicate + "'"
            else:
                s += sep + "/" + self.consequents[i].predicate + "/"
            sep = " "

        return s
