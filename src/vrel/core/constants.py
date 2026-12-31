from vrel.entity.Sentinel import Sentinel
from vrel.entity.Variable import ANONYMOUS, Variable

# abstract word categories
TERMINAL = "terminal"
GAMMA = "gamma"
DELTA = "delta"
# a text consists of one or more sentences
TEXT_CATEGORY = "text"
SENTENCE_CATEGORY = "s"

# output types
RESOLVE_NAME = "resolve_name"
UNKNOWN_WORD = "unknown_word"
NO_SENTENCE = "no_sentence"
NOT_UNDERSTOOD = "not_understood"

# position types
POS_TYPE_RELATION = "relation"
POS_TYPE_WORD_FORM = "word-form"
POS_TYPE_REG_EXP = "reg-exp"

# special syntactic categories
CATEGORY_LITERAL = "literal"
CATEGORY_VALUE = "value"
CATEGORY_FORMAT = "format"
CATEGORY_PROPER_NOUN = "proper_noun"

E1 = Variable("E1")
E2 = Variable("E2")
E3 = Variable("E3")
E4 = Variable("E4")
E5 = Variable("E5")

# the anonymous variable: `Atom("walk", _, E1)`
_ = Variable(ANONYMOUS)


# cardinalities (order of magnitude)
ONE = 1
SMALL = 10
MEDIUM = 100
LARGE = 1000
VERY_LARGE = 10000
INFINITE = 1000000000000
UNKNOWN = 500
IGNORED = "ignored"

# special predicates
PRED_NAME = "name"
SAME_AS = "same_as"
FEATURE = "feature"

# internal predicates
DISJUNCTION = "$disjunction"
UNIFICATION = "$unification"
CONSTANT = "$constant"

# some common semantic variables
AUTO = Sentinel("<auto-generate>")
COMBINED = Sentinel("combined")
SEPARATE = Sentinel("separate")

SYN_FUNCTION_SUBJECT = "sub"
SYN_FUNCTION_OBJECT = "obj"
SYN_FUNCTION_INDIRECT_OBJECT = "iobj"
SYN_FUNCTION_OBLIQUE = "obl"
SYN_FUNCTION_PRED = "pred"
