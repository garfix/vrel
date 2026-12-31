from vrel.entity.ParseTreeNode import ParseTreeNode
from vrel.processor.parser.helper.sentence_extractor import extract_sentences


class SortBySentenceCount:
    """
    Fewer sentences are better
    """

    def sort(self, trees: list[ParseTreeNode]) -> list[ParseTreeNode]:
        return sorted(trees, key=lambda tree: len(extract_sentences(tree)))
