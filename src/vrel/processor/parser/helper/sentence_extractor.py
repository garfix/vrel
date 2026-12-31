from vrel.core.constants import SENTENCE_CATEGORY, TEXT_CATEGORY
from vrel.entity.ParseTreeNode import ParseTreeNode


def extract_sentences(text: ParseTreeNode) -> list[ParseTreeNode]:
    """
    Returns the sentences of a text: text(s(...) text(s(...)))
    """
    sentences = []

    for child in text.children:
        if child.category == SENTENCE_CATEGORY:
            sentences.append(child)
        elif child.category == TEXT_CATEGORY:
            sentences.extend(extract_sentences(child))

    return sentences
