from __future__ import annotations
from vrel.entity.GrammarRule import GrammarRule


class Grammar:

    index: dict[str, dict[int, list[GrammarRule]]]

    def __init__(self, grammar_rules: list[GrammarRule]):
        self.index = {}
        for rule in grammar_rules:
            self.add_rule(rule)

    def copy(self) -> Grammar:
        g = Grammar([])
        for category, rules in self.index.items():
            g.index[category] = {argument_count: [*rules[argument_count]] for argument_count in rules}
        return g

    def with_rules(self, grammar_rules: list[GrammarRule]) -> Grammar:
        """
        A copy with these rules added
        """
        g = self.copy()
        for rule in grammar_rules:
            g.add_rule(rule)
        return g

    def add_rule(self, rule: GrammarRule):
        antecedent = rule.antecedent.predicate
        argument_count = len(rule.antecedent.arguments)

        if not antecedent in self.index:
            self.index[antecedent] = {}
        if not argument_count in self.index[antecedent]:
            self.index[antecedent][argument_count] = []

        # create a variant of the rule for all permutations of optional constituents
        for variant in self.create_rule_variants(rule):
            self.index[antecedent][argument_count].append(variant)

    def find_rules(self, antecedent: str, argument_count: int) -> list[GrammarRule]:
        if antecedent in self.index and argument_count in self.index[antecedent]:
            return self.index[antecedent][argument_count]
        else:
            return []

    def find_argument_counts(self, antecedent: str) -> list[GrammarRule]:
        if antecedent in self.index:
            return self.index[antecedent]
        else:
            return []

    def create_rule_variants(self, rule: GrammarRule) -> list[GrammarRule]:
        consequent_variants = self.create_rule_variants_rest(rule, 0, [[]])

        variants = []
        for consequent_variant in consequent_variants:
            variants.append(rule.with_consequents(consequent_variant))

        return variants

    def create_rule_variants_rest(self, rule: GrammarRule, index: 0, variants: list[list]) -> list[GrammarRule]:
        if index == len(rule.consequents):
            return variants

        consequent = rule.consequents[index]
        look_ahead_consequent = rule.consequents[index + 1] if index + 1 < len(rule.consequents) else None

        skip = 1

        # 'the'?_...
        if (
            index == 0
            and consequent.optional
            and not consequent.separator
            and look_ahead_consequent
            and look_ahead_consequent.separator
        ):
            new_variants = [v + [consequent, look_ahead_consequent] for v in variants]
            new_variants.extend(variants)
            skip = 2
        # ... _'the'? ...
        elif (
            consequent.separator
            and look_ahead_consequent
            and look_ahead_consequent.optional
            and not look_ahead_consequent.separator
        ):
            new_variants = [v + [consequent, look_ahead_consequent] for v in variants]
            new_variants.extend(variants)
            skip = 2
        # ... ~ ...
        elif consequent.optional:
            new_variants = [v + [consequent] for v in variants]
            new_variants.extend(variants)
        else:
            new_variants = [v + [consequent] for v in variants]

        return self.create_rule_variants_rest(rule, index + skip, new_variants)
