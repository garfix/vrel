from __future__ import annotations
import copy
from vrel.entity.Atom import Atom
from vrel.entity.GrammarRule import GrammarRule


class ParseTreeNode:

    category: str
    children: list[ParseTreeNode]
    form: str
    rule: GrammarRule
    # the number of regular expression nodes below and including this node
    # including it here is a speed measure
    reg_exp_count: int
    sem: list[Atom]

    def __init__(
        self,
        category: str,
        children: list[ParseTreeNode],
        form: str,
        rule: GrammarRule,
        reg_exp_count: int,
        sem: list[Atom] = [],
    ):
        self.category = category
        self.children = children
        self.form = form
        self.rule = rule
        self.reg_exp_count = reg_exp_count
        self.sem = sem

    def copy(self) -> ParseTreeNode:
        return copy.copy(self)

    def with_children(self, children: list[ParseTreeNode]) -> ParseTreeNode:
        n = self.copy()
        n.children = children
        return n

    def with_rule(self, rule: GrammarRule) -> ParseTreeNode:
        n = self.copy()
        n.rule = rule
        return n

    def with_sem(self, sem: list[Atom]) -> ParseTreeNode:
        n = self.copy()
        n.sem = sem
        return n

    def is_leaf_node(self) -> bool:
        return len(self.children) == 0

    def get_text(self) -> str:
        """
        Returns the text of the phrase
        """
        text = self.form
        for child in self.children:
            text += child.get_text()
        return text

    def __str__(self, indent: str = ""):
        body = ""

        func1 = self.rule.antecedent.syntactic_function + ":" if self.rule.antecedent.syntactic_function else ""

        if indent == "":
            body = func1 + self.category + " (" + str(self.rule.antecedent.arguments) + ")\n"

        for i, child in enumerate(self.children):

            func = (self.rule.consequents[i].syntactic_function + ":") if self.rule.consequents[i].syntactic_function else ""

            if child.form != "":
                body += indent + "+- " + func + child.category + " '" + child.form + "'\n"
                continue

            body += indent + "+- " + func + child.category + "(" + str(child.rule.antecedent.arguments) + ")\n"
            newIndent = indent
            if i < len(self.children) - 1:
                newIndent += "|  "
            else:
                newIndent += "   "
            body += child.__str__(newIndent)

        return body

    def inline_str(self):
        body = ""
        sep = ""
        for i, child in enumerate(self.children):
            if child.form == " ":
                pass
            elif child.form != "":
                body += sep
                body += child.category + " '" + child.form + "'"
            else:
                body += sep
                body += child.inline_str()
            sep = " "

        return self.category + "(" + body + ")"
