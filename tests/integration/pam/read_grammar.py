from vrel.core.constants import E1, E2, E3
from vrel.entity.Atom import Atom
from vrel.entity.Reference import Reference
from vrel.entity.Variable import Variable

C1 = Variable("C1")
C2 = Variable("C2")
C3 = Variable("C3")


def get_read_grammar():
    return [
        # sentence
        {
            "syn": "s() -> question()+'?'",
            "sem": lambda question: None,
        },
        {
            "syn": "s() -> story()",
            "sem": lambda story: None,
        },
        # story of declarative sentences
        {
            "syn": "story() -> decl(C1) story()",
            "sem": lambda decl, story: None,
        },
        {
            "syn": "story() -> decl(C1)",
            "sem": lambda decl: None,
        },
        {"syn": "s() -> command()+'.'", "sem": lambda command: None},
        {
            "syn": "command() -> 'tell' 'the' 'story' 'from' obl:np(E1)+'\\'s' 'point' 'of' 'view'",
            "sem": lambda np: Atom("intent_tell_story", [Atom("narrate", E1).mod(np)]),
        },
        # question
        {
            "syn": "question() -> 'why' 'did' sub:np(E1) pred:vp(C1, E1)",
            "sem": lambda np, vp: Atom("intent_explanation", [vp.mod(np)]),
        },
        {
            "syn": "question() -> 'why' 'did' sub:np(E1) 'decide' 'to' pred:vp(C1, E1)",
            "sem": lambda np, vp: Atom("intent_choice", [vp.mod(np)]),
        },
        {
            "syn": "question() -> 'what' 'were' 'the' 'consequences' 'of' s_continuous(C1)",
            "sem": lambda s_continuous: Atom("intent_consequences", [s_continuous]),
        },
        {
            "syn": "question() -> 'how' 'did' sub:np(E1) pred:vp(C1, E1)",
            "sem": lambda np, vp: Atom("intent_method", [vp.mod(np)]),
        },
        {
            "syn": "question() -> 'what' 'happened' 'when' decl_clause(C1)",
            "sem": lambda decl_clause: Atom("intent_happened", [decl_clause]),
        },
        {
            "syn": "question() -> 'what' 'would' 'have' 'happened' 'if' sub:np(E1) 'hadn\\'t' pred:vp(C1, E1)",
            "sem": lambda np, vp: Atom("intent_what_if_not", [vp.mod(np)]),
        },
        # continuous
        {
            # John's pulling over ...
            "syn": 's_continuous(C1) -> sub:np(E1)+"\'s" pred:vp_continuous(C1, E1)',
            "sem": lambda np, vp: vp.mod(np),
        },
        {
            "syn": "s_continuous(C1) -> sub:np(E1) pred:vp_continuous(C1, E1)",
            "sem": lambda np, vp: vp.mod(np),
        },
        # declarative
        {
            "syn": "decl(C1) -> sub:np(E1) pred:vp(C1, E1)+'.'",
            "sem": lambda np, vp: Atom("intent_understand", [vp.mod(np)]),
        },
        {
            # He got a gun and walked into the liquor store.
            "syn": "decl(C1) -> sub:np(E1) pred:vp(C1, E1) and_vp(C2, E1)+'.'",
            "sem": lambda np, vp, and_vp: Atom("intent_understand", [vp.mod(np), and_vp]),
        },
        {
            # The owner gave John the money and John left.
            "syn": "decl(C1) -> decl_clause(C1) 'and' decl_clause(C2)+'.'",
            "sem": lambda clause1, clause2: Atom("intent_understand", [clause1, clause2]),
        },
        {
            # John offered money, but Bill refused.
            "syn": "decl(C1) -> decl_clause(C1)+',' 'but' decl_clause(C2)+'.'",
            "sem": lambda clause1, clause2: Atom("intent_understand", [clause1, clause2]),
        },
        {
            # John had gotten a summons, and was told ...
            "syn": "decl(C1) -> sub:np(E1) pred:vp(C1, E1)+',' and_vp(C2, E1)+'.'",
            "sem": lambda np, vp, and_vp: Atom("intent_understand", [vp.mod(np), and_vp]),
        },
        {
            # John had just enough money to buy either a stereo or a television, but ...
            "syn": "decl(C1) -> sub:np(E1) 'had' 'just' 'enough' 'money' 'to' 'buy' 'either' option(C1, E1) 'or' option(C2, E1)+',' 'but' decl_clause(C3)+'.'",
            "sem": lambda np, option1, option2, clause: Atom("intent_understand", [option1.mod(np), option2, clause]),
        },
        {
            # John walked over to the treasure quietly.
            "syn": "decl(C1) -> sub:np(E1) pred:vp(C1, E1) adverb(C1, E1)+'.'",
            "sem": lambda np, vp, adverb: Atom("intent_understand", [vp.mod(np), adverb]),
        },
        # each option is an event of its own: John could buy a stereo, John could buy a television
        {"syn": "option(C1, sub:E1) -> obj:np(E2)", "sem": lambda np: Atom("can_buy", C1, E1, E2).mod(np)},
        # the order of the sentences is the order of the events
        {"syn": "decl(C1) -> 'one' 'day'+',' decl(C1)", "sem": lambda decl: decl},
        {"syn": "decl(C1) -> 'then' decl(C1)", "sem": lambda decl: decl},
        {"syn": "decl(C1) -> 'before' np(E1) decl(C1)", "sem": lambda np, decl: decl},
        {
            # a clause of its own, with the same subject
            "syn": "and_vp(C1, sub:E1) -> 'and' vp(C1, E1)",
            "sem": lambda vp: vp,
        },
        {
            "syn": "decl_clause(C1) -> sub:nominal(E1) pred:vp(C1, E1)",
            "sem": lambda np, vp: vp.mod(np),
        },
        {
            "syn": "decl(C1) -> sub:np(E1) 'and' obl:np(E2) 'were' 'married'+'.'",
            "sem": lambda np1, np2: Atom("intent_understand", [Atom("be_married", C1, E1, E2).mod(np1).mod(np2)]),
        },
        # verb phrase
        #  modifiers
        {"syn": "vp(C1, E1) -> vp(C1, E1) pp(C1)", "sem": lambda vp, pp: vp.mod(pp)},
        {"syn": "vp(C1, E1) -> copula() adjp(C1, E1)", "sem": lambda copula, adjp: adjp},
        #  variants
        {
            "syn": "vp(C1, E1) -> vp(C1, E1, E2) obj:nominal(E2)",
            "sem": lambda vp, np: vp.mod(np),
        },
        {
            # [E1:John] wanted [[E1] to watch the game]
            "syn": "vp(C1, E1) -> vp(C1, E1, E2) obj:nominal(E2, E1)",
            "sem": lambda vp, nominal: vp.mod(nominal),
        },
        {
            "syn": "vp(C1, E1) -> vp(C1, E1, E2, E3) obj:nominal(E2) iobj:nominal(E3)",
            "sem": lambda vp, nominal1, nominal2: vp.mod(nominal1).mod(nominal2),
        },
        {
            # asked [E2:a farmer] [[E2] to tell him ...]
            "syn": "vp(C1, E1) -> vp(C1, E1, E2, E3) obj:nominal(E2) iobj:nominal(E3, E2)",
            "sem": lambda vp, nominal1, nominal2: vp.mod(nominal1).mod(nominal2),
        },
        {
            # double object: gave [E3:John] [E2:the money]
            "syn": "vp(C1, E1) -> verb_double_object(C1, E1, E2, E3) iobj:np(E3) obj:np(E2)",
            "sem": lambda verb, np1, np2: verb.mod(np1).mod(np2),
        },
        {
            # give [E2:it] to [E3:him]
            "syn": "vp(C1, E1) -> verb_double_object(C1, E1, E2, E3) obj:np(E2) 'to' obl:np(E3)",
            "sem": lambda verb, np1, np2: verb.mod(np1).mod(np2),
        },
        {
            # let [E3:John] have [E2:the bicycle]
            "syn": "vp(C1, E1) -> 'let' obj:np(E3) 'have' obj:np(E2)",
            "sem": lambda np1, np2: Atom("give", C1, E1, E2, E3).mod(np1).mod(np2),
        },
        {
            # passive: pulled over by [E2:a cop]
            "syn": "vp(C1, E1) -> 'was' participle(C1, E2, E1) 'by' obl:np(E2)",
            "sem": lambda participle, np: participle.mod(np),
        },
        {
            # passive: was told [E3:that ...]
            "syn": "vp(C1, E1) -> 'was' participle(C1, E2, E1, E3) iobj:nominal(E3)",
            "sem": lambda participle, nominal: participle.mod(nominal),
        },
        # passive: was killed
        {"syn": "vp(C1, E1) -> 'was' participle(C1, E1)", "sem": lambda participle: participle},
        {"syn": "vp(C1, E1) -> 'had' 'to' vp(C1, E1)", "sem": lambda vp: vp.mod(Atom("must", C1)), "boost": 1},
        # passive: his license would be taken away
        {"syn": "vp(C1, E1) -> 'be' participle(C1, E2, E1)", "sem": lambda participle: participle},
        # in this expression, "him" is always the subject
        {"syn": "vp(C1, E1) -> 'had' obj:np(E2) 'on' 'him'", "sem": lambda np: Atom("have", C1, E1, E2).mod(np)},
        {"syn": "vp(C1, E1) -> vp(C1, E1) 'the' 'previous' 'week'", "sem": lambda vp: vp},
        #  auxiliaries
        {"syn": "vp(C1, E1) -> 'had' 'just' vp(C1, E1)", "sem": lambda vp: vp},
        {"syn": "vp(C1, E1) -> 'happened' 'to' vp(C1, E1)", "sem": lambda vp: vp},
        {"syn": "vp(C1, E1) -> 'also' vp(C1, E1)", "sem": lambda vp: vp},
        {"syn": "vp(C1, E1) -> 'decided' 'to' vp(C1, E1)", "sem": lambda vp: vp},
        {"syn": "vp(C1, E1) -> 'be' adjp(C1, E1)", "sem": lambda adjp: adjp},
        {"syn": "vp(C1, E1) -> 'would' vp(C1, E1)", "sem": lambda vp: vp},
        {"syn": "vp(C1, E1) -> 'didn\\'t' vp(C1, E1)", "sem": lambda vp: vp.mod(Atom("negated", C1))},
        {"syn": "vp(C1, E1) -> 'would' 'not' 'agree'", "sem": lambda: Atom("refuse", C1, E1)},
        {"syn": "vp(C1, E1) -> 'only' 'had' 'enough' 'money' 'for' 'one'", "sem": lambda: Atom("money_for_one", C1, E1)},
        #  implementations
        {"syn": "vp(C1, E1) -> verb(C1, E1)", "sem": lambda verb: verb},
        {"syn": "vp(C1, E1, E2) -> verb(C1, E1, E2)", "sem": lambda verb: verb},
        {"syn": "vp(C1, E1, E2, E3) -> verb(C1, E1, E2, E3)", "sem": lambda verb: verb},
        #  continuous
        {
            "syn": "vp_continuous(C1, E1) -> verb_continuous(C1, E1) pp(C1)",
            "sem": lambda verb_continuous, pp: verb_continuous.mod(pp),
        },
        {
            "syn": "vp_continuous(C1, E1) -> verb_continuous(C1, E1, E2) obj:np(E2)",
            "sem": lambda verb_continuous, np: verb_continuous.mod(np),
        },
        {
            # asking [E2:Bill] [[E2] to give him the bicycle]
            "syn": "vp_continuous(C1, E1) -> verb_continuous(C1, E1, E2, E3) obj:nominal(E2) iobj:nominal(E3, E2)",
            "sem": lambda verb, nominal1, nominal2: verb.mod(nominal1).mod(nominal2),
        },
        {
            # double object: giving [E3:John] [E2:the money]
            "syn": "vp_continuous(C1, E1) -> verb_double_object_continuous(C1, E1, E2, E3) iobj:np(E3) obj:np(E2)",
            "sem": lambda verb, np1, np2: verb.mod(np1).mod(np2),
        },
        # verb
        {"syn": "verb(C1, E1) -> 'pulled' 'over'", "sem": lambda: Atom("pull_over", C1, E1)},
        {"syn": "verb(C1, E1) -> 'pull' 'over'", "sem": lambda: Atom("pull_over", C1, E1)},
        {"syn": "verb(C1, E1) -> 'go' 'over'", "sem": lambda: Atom("go_over", C1, E1)},
        {"syn": "verb(C1, E1) -> 'was'", "sem": lambda: Atom("be", C1, E1)},
        {"syn": "verb(C1, E1, E2) -> 'picked' 'up'", "sem": lambda: Atom("pick_up", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'pick' 'up'", "sem": lambda: Atom("pick_up", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'got' 'into'", "sem": lambda: Atom("get_into", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2, E3) -> 'ask'", "sem": lambda: Atom("ask", C1, E1, E2, E3)},
        {"syn": "verb(C1, E1, E2, E3) -> 'asked'", "sem": lambda: Atom("ask", C1, E1, E2, E3)},
        {"syn": "verb(C1, E1, E2, E3) -> 'tell'", "sem": lambda: Atom("tell", C1, E1, E2, E3)},
        {"syn": "verb(C1, E1) -> 'go'", "sem": lambda: Atom("go", C1, E1)},
        {"syn": "verb(C1, E1) -> 'walked'", "sem": lambda: Atom("walk", C1, E1)},
        {"syn": "verb(C1, E1) -> 'leave'", "sem": lambda: Atom("leave", C1, E1)},
        {"syn": "verb(C1, E1) -> 'left'", "sem": lambda: Atom("leave", C1, E1)},
        {"syn": "verb(C1, E1, E2) -> 'wanted'", "sem": lambda: Atom("want", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'get'", "sem": lambda: Atom("get", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'threaten'", "sem": lambda: Atom("threaten", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'got'", "sem": lambda: Atom("get", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2, E3) -> 'told'", "sem": lambda: Atom("tell", C1, E1, E2, E3)},
        {"syn": "verb_double_object(C1, E1, E2, E3) -> 'give'", "sem": lambda: Atom("give", C1, E1, E2, E3)},
        {"syn": "verb_double_object(C1, E1, E2, E3) -> 'gave'", "sem": lambda: Atom("give", C1, E1, E2, E3)},
        {"syn": "verb(C1, E1) -> 'walked' 'over'", "sem": lambda: Atom("walk_over", C1, E1)},
        {"syn": "verb(C1, E1) -> 'walk' 'over'", "sem": lambda: Atom("walk_over", C1, E1)},
        {"syn": "verb(C1, E1) -> 'refused'", "sem": lambda: Atom("refuse", C1, E1)},
        {"syn": "verb(C1, E1, E2) -> 'break'", "sem": lambda: Atom("break", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'went' 'through'", "sem": lambda: Atom("go_through", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'gotten'", "sem": lambda: Atom("get", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'remembered'", "sem": lambda: Atom("remember", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'forget'", "sem": lambda: Atom("forget", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'took'", "sem": lambda: Atom("take", C1, E1, E2)},
        {"syn": "verb(C1, E1) -> 'drove' 'away'", "sem": lambda: Atom("drive_away", C1, E1)},
        {"syn": "verb_double_object(C1, E1, E2, E3) -> 'offer'", "sem": lambda: Atom("offer", C1, E1, E2, E3)},
        {"syn": "verb(C1, E1, E2) -> 'had'", "sem": lambda: Atom("have", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'watch'", "sem": lambda: Atom("watch", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'watched'", "sem": lambda: Atom("watch", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'wrote'", "sem": lambda: Atom("write", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'fail'", "sem": lambda: Atom("fail_course", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'failed'", "sem": lambda: Atom("fail_course", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'buy'", "sem": lambda: Atom("buy", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'bought'", "sem": lambda: Atom("buy", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'steal'", "sem": lambda: Atom("steal", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'stole'", "sem": lambda: Atom("steal", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'ask' 'for'", "sem": lambda: Atom("ask_for", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'asked' 'for'", "sem": lambda: Atom("ask_for", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'take'", "sem": lambda: Atom("take", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'said'", "sem": lambda: Atom("say", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'put' 'on'", "sem": lambda: Atom("put_on", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'got' 'out'", "sem": lambda: Atom("get_out", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'win'", "sem": lambda: Atom("win", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'cut'", "sem": lambda: Atom("cut", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'loved'", "sem": lambda: Atom("love", C1, E1, E2)},
        {"syn": "verb(C1, E1, E2) -> 'need'", "sem": lambda: Atom("need", C1, E1, E2)},
        # to sneak is to walk quietly
        {
            "syn": "verb(C1, E1) -> 'sneak' 'over'",
            "sem": lambda: Atom("walk_over", C1, E1).mod(Atom("quiet", C1, E1)),
        },
        # adverb: the way something is done
        {"syn": "adverb(C1, E1) -> 'quietly'", "sem": lambda: Atom("quiet", C1, E1)},
        # participle, with the arguments of the active verb
        {"syn": "participle(C1, E1, E2) -> 'pulled' 'over'", "sem": lambda: Atom("stop", C1, E1, E2)},
        {"syn": "participle(C1, E1, E2) -> 'taken' 'away'", "sem": lambda: Atom("take_away", C1, E1, E2)},
        {"syn": "participle(C1, E1) -> 'killed'", "sem": lambda: Atom("die", C1, E1)},
        {"syn": "participle(C1, E1, E2) -> 'guarded'", "sem": lambda: Atom("guard", C1, E1, E2)},
        {"syn": "participle(C1, E1, E2, E3) -> 'told'", "sem": lambda: Atom("tell", C1, E1, E2, E3)},
        {"syn": "verb(C1, E1, E2) -> 'get' 'into'", "sem": lambda: Atom("get_into", C1, E1, E2)},
        # verb continuous
        {"syn": "verb_continuous(C1, E1, E2) -> 'drinking'", "sem": lambda: Atom("drink", C1, E1, E2)},
        {"syn": "verb_continuous(C1, E1, E2) -> 'picking' 'up'", "sem": lambda: Atom("pick_up", C1, E1, E2)},
        {"syn": "verb_continuous(C1, E1, E2) -> 'getting' 'into'", "sem": lambda: Atom("get_into", C1, E1, E2)},
        {"syn": "verb_continuous(C1, E1) -> 'walking' 'over'", "sem": lambda: Atom("walk_over", C1, E1)},
        {"syn": "verb_continuous(C1, E1, E2, E3) -> 'asking'", "sem": lambda: Atom("ask", C1, E1, E2, E3)},
        {"syn": "verb_continuous(C1, E1) -> 'standing'", "sem": lambda: Atom("stand", C1, E1)},
        {"syn": "verb_continuous(C1, E1) -> 'pulling' 'over'", "sem": lambda: Atom("pull_over", C1, E1)},
        {"syn": "verb_continuous(C1, E1, E2) -> 'getting'", "sem": lambda: Atom("get", C1, E1, E2)},
        {"syn": "verb_continuous(C1, E1, E2) -> 'threatening'", "sem": lambda: Atom("threaten", C1, E1, E2)},
        {
            "syn": "verb_double_object_continuous(C1, E1, E2, E3) -> 'giving'",
            "sem": lambda: Atom("give", C1, E1, E2, E3),
        },
        # adjective phrase
        {"syn": "adjp(C1, E1) -> adj(C1, E1)", "sem": lambda adj: adj},
        {"syn": "adj(C1, E1) -> 'hungry'", "sem": lambda: Atom("hungry", C1, E1)},
        {"syn": "adj(C1, E1) -> 'lost'", "sem": lambda: Atom("lost", C1, E1)},
        {"syn": "adj(C1, E1) -> 'a' 'terrific' 'football' 'fan'", "sem": lambda: Atom("football_fan", C1, E1)},
        # copula
        {"syn": "copula() -> 'was'", "sem": lambda: None},
        # nominal
        {"syn": "nominal(E1) -> np(E1)", "sem": lambda np: np},
        {"syn": "nominal(E1) -> noun_clause(E1)", "sem": lambda noun_clause: noun_clause},
        {"syn": "nominal(E1, E2) -> noun_clause(E1, E2)", "sem": lambda noun_clause: noun_clause},
        # noun phrase
        {"syn": "np(E1) -> nbar(E1)", "sem": lambda nbar: nbar},
        {"syn": "np(E1) -> pronoun(E1)", "sem": lambda pronoun: pronoun},
        {"syn": "np(E1) -> 'the' nbar(E1)", "sem": lambda nbar: nbar, "ref": Reference(E1)},
        {
            # Bill's bicycle
            "syn": "np(E1) -> np(E2)+'\\'s' nbar(E1)",
            "sem": lambda np, nbar: nbar.mod(Atom("of", E1, E2)).mod(np),
            "ref": Reference(E1),
        },
        {
            # the Giants' game
            "syn": "np(E1) -> 'the' 'giants'+'\\'' 'game'",
            "sem": lambda: Atom("football_game", E1),
        },
        {
            # his arm
            "syn": "np(E1) -> possessive_pronoun(E2) nbar(E1)",
            "sem": lambda pronoun, nbar: nbar.mod(Atom("of", E1, E2)).mod(pronoun),
            "ref": Reference(E1),
        },
        {"syn": "np(E1) -> det(E1) nbar(E1)", "sem": lambda det, nbar: nbar.with_determiner(det)},
        # prepositional phase
        {"syn": "pp(E1) -> preposition(E1, E2) obl:np(E2)", "sem": lambda preposition, np: preposition.mod(np)},
        # preposition
        {"syn": "preposition(E1, E2) -> 'to'", "sem": lambda: Atom("to", E1, E2)},
        {"syn": "preposition(E1, E2) -> 'into'", "sem": lambda: Atom("into", E1, E2)},
        {"syn": "preposition(E1, E2) -> 'by'", "sem": lambda: Atom("by", E1, E2)},
        {"syn": "preposition(E1, E2) -> 'of'", "sem": lambda: Atom("of", E1, E2)},
        {"syn": "preposition(E1, E2) -> 'for'", "sem": lambda: Atom("for", E1, E2)},
        {"syn": "preposition(E1, E2) -> 'in'", "sem": lambda: Atom("in", E1, E2)},
        # nbar
        {"syn": "nbar(E1) -> 'hot' nbar(E1)", "sem": lambda nbar: nbar.mod(Atom("hot", E1))},
        {"syn": "nbar(E1) -> noun(E1)", "sem": lambda noun: noun},
        {"syn": "nbar(E1) -> nbar(E1) pp(E1)", "sem": lambda nbar, pp: nbar.mod(pp)},
        {
            "syn": "nbar(E1) -> nbar(E1) relative_clause(E1)",
            "sem": lambda nbar, relative_clause: nbar.mod(relative_clause),
        },
        {"syn": "nbar(E1) -> nbar(E1) 'due' 'the' 'next' 'day'", "sem": lambda nbar: nbar.mod(Atom("due", E1, "next day"))},
        # relative clause
        {"syn": "relative_clause(sub:E1) -> vp_continuous(C1, E1)", "sem": lambda vp_continuous: vp_continuous},
        # noun clause
        {
            "syn": "noun_clause(E1) -> 'where' decl_clause(C1)",
            "sem": lambda decl_clause: Atom("where", E1, C1).mod(decl_clause),
        },
        {
            "syn": "noun_clause(C1, sub:E1) -> 'to' vp(C1, E1)",
            "sem": lambda vp: vp,
        },
        {
            # John loved [drinking hot coffee]
            "syn": "noun_clause(C1, sub:E1) -> vp_continuous(C1, E1)",
            "sem": lambda vp: vp,
        },
        {
            # he told the owner [he wanted some money]
            "syn": "noun_clause(C1) -> decl_clause(C1)",
            "sem": lambda decl_clause: decl_clause,
        },
        {
            # he asked him [if he would give it to him]
            "syn": "noun_clause(C1) -> 'if' decl_clause(C1)",
            "sem": lambda decl_clause: decl_clause,
        },
        {
            # he told him [he would break his arm if he didn't give it to him]
            "syn": "noun_clause(C1) -> decl_clause(C1) 'if' decl_clause(C2)",
            "sem": lambda clause1, clause2: clause1.mod(Atom("if", C1, C2)).mod(clause2),
        },
        {
            # he was told that [if he got another violation, his license would be taken away]
            "syn": "noun_clause(C1) -> 'if' decl_clause(C2)+',' decl_clause(C1)",
            "sem": lambda clause2, clause1: clause1.mod(Atom("if", C1, C2)).mod(clause2),
        },
        {"syn": "noun_clause(C1) -> 'that' noun_clause(C1)", "sem": lambda noun_clause: noun_clause},
        # determiner
        {"syn": "det(E1) -> 'a'", "sem": lambda: None},
        {"syn": "det(E1) -> 'an'", "sem": lambda: None},
        {"syn": "det(E1) -> 'some'", "sem": lambda: None},
        {"syn": "det(E1) -> 'another'", "sem": lambda: None},
        {"syn": "det(E1) -> 'a' 'couple' 'of'", "sem": lambda: None},
        # noun
        {"syn": "noun(E1) -> proper_noun(E1)", "sem": lambda proper_noun: proper_noun},
        {"syn": "noun(E1) -> 'michelin' 'guide'", "sem": lambda: Atom("michelin_guide", E1)},
        {"syn": "noun(E1) -> 'car'", "sem": lambda: Atom("car", E1)},
        {"syn": "noun(E1) -> 'automobile'", "sem": lambda: Atom("car", E1)},
        {"syn": "noun(E1) -> 'farmer'", "sem": lambda: Atom("farmer", E1)},
        {"syn": "noun(E1) -> 'side'", "sem": lambda: Atom("side", E1)},
        {"syn": "noun(E1) -> 'road'", "sem": lambda: Atom("road", E1)},
        {"syn": "noun(E1) -> 'money'", "sem": lambda: Atom("money", E1)},
        {"syn": "noun(E1) -> 'gun'", "sem": lambda: Atom("gun", E1)},
        {"syn": "noun(E1) -> 'liquor' 'store'", "sem": lambda: Atom("liquor_store", E1)},
        {"syn": "noun(E1) -> 'owner'", "sem": lambda: Atom("owner", E1)},
        {"syn": "noun(E1) -> 'shopkeeper'", "sem": lambda: Atom("owner", E1)},
        {"syn": "noun(E1) -> 'bicycle'", "sem": lambda: Atom("bicycle", E1)},
        {"syn": "noun(E1) -> 'arm'", "sem": lambda: Atom("arm", E1)},
        # "five dollars for it" is a single phrase
        {"syn": "noun(E1) -> 'five' 'dollars'", "sem": lambda: Atom("dollars", E1)},
        {"syn": "noun(E1) -> 'cop'", "sem": lambda: Atom("cop", E1)},
        {"syn": "noun(E1) -> 'red' 'light'", "sem": lambda: Atom("red_light", E1)},
        {"syn": "noun(E1) -> 'summons'", "sem": lambda: Atom("summons", E1)},
        {"syn": "noun(E1) -> 'violation'", "sem": lambda: Atom("violation", E1)},
        {"syn": "noun(E1) -> 'speeding'", "sem": lambda: Atom("speeding", E1)},
        {"syn": "noun(E1) -> 'license'", "sem": lambda: Atom("license", E1)},
        # "two tickets" is treated as a single thing
        {"syn": "noun(E1) -> 'two' 'tickets'", "sem": lambda: Atom("tickets", E1)},
        {"syn": "noun(E1) -> 'tickets'", "sem": lambda: Atom("tickets", E1)},
        {"syn": "noun(E1) -> 'whole' 'incident'", "sem": lambda: Atom("incident", E1)},
        {"syn": "noun(E1) -> 'football' 'game'", "sem": lambda: Atom("football_game", E1)},
        {"syn": "noun(E1) -> 'paper'", "sem": lambda: Atom("paper", E1)},
        {"syn": "noun(E1) -> 'civics'", "sem": lambda: Atom("civics", E1)},
        {"syn": "noun(E1) -> 'stereo'", "sem": lambda: Atom("stereo", E1)},
        {"syn": "noun(E1) -> 'television'", "sem": lambda: Atom("television", E1)},
        {"syn": "noun(E1) -> 'television' 'set'", "sem": lambda: Atom("television", E1)},
        {"syn": "noun(E1) -> 'extension'", "sem": lambda: Atom("extension", E1)},
        {"syn": "noun(E1) -> 'second' 'job'", "sem": lambda: Atom("job", E1)},
        {"syn": "noun(E1) -> 'bolshoi' 'ballet'", "sem": lambda: Atom("ballet", E1)},
        {"syn": "noun(E1) -> 'ballet'", "sem": lambda: Atom("ballet", E1)},
        {"syn": "noun(E1) -> 'channel' '3'", "sem": lambda: Atom("channel", E1)},
        {"syn": "noun(E1) -> 'lawnmower'", "sem": lambda: Atom("lawnmower", E1)},
        {"syn": "noun(E1) -> 'coffee'", "sem": lambda: Atom("coffee", E1)},
        {"syn": "noun(E1) -> 'thermos'", "sem": lambda: Atom("thermos", E1)},
        {"syn": "noun(E1) -> 'car' 'accident'", "sem": lambda: Atom("accident", E1)},
        {"syn": "noun(E1) -> 'job'", "sem": lambda: Atom("job", E1)},
        {"syn": "noun(E1) -> 'employment'", "sem": lambda: Atom("job", E1)},
        {"syn": "noun(E1) -> 'treasure'", "sem": lambda: Atom("treasure", E1)},
        {"syn": "noun(E1) -> 'dragon'", "sem": lambda: Atom("dragon", E1)},
        {"syn": "noun(E1) -> 'race'", "sem": lambda: Atom("race", E1)},
        {"syn": "noun(E1) -> 'stockcar' 'race'", "sem": lambda: Atom("race", E1)},
        {"syn": "noun(E1) -> 'ignition' 'wire'", "sem": lambda: Atom("ignition_wire", E1)},
        # a course in civics
        {"syn": "noun(E1) -> 'course' 'in' noun(E1)", "sem": lambda noun: noun},
        # pronoun
        {
            "syn": "pronoun(E1) -> 'she'",
            "sem": lambda: Atom("female", E1),
            "ref": Reference(E1, pronoun=True),
        },
        {"syn": "pronoun(E1) -> 'he'", "sem": lambda: Atom("male", E1), "ref": Reference(E1, pronoun=True)},
        {
            "syn": "pronoun(E1) -> 'her'",
            "sem": lambda: Atom("female", E1),
            "ref": Reference(E1, pronoun=True),
        },
        {"syn": "pronoun(E1) -> 'him'", "sem": lambda: Atom("male", E1), "ref": Reference(E1, pronoun=True)},
        {"syn": "pronoun(E1) -> 'it'", "sem": lambda: Atom("thing", E1), "ref": Reference(E1, pronoun=True)},
        {"syn": "pronoun(E1) -> 'them'", "sem": lambda: Atom("several", E1), "ref": Reference(E1, pronoun=True)},
        {
            "syn": "possessive_pronoun(E1) -> 'her'",
            "sem": lambda: Atom("female", E1),
            "ref": Reference(E1, pronoun=True),
        },
        {
            "syn": "possessive_pronoun(E1) -> 'his'",
            "sem": lambda: Atom("male", E1),
            "ref": Reference(E1, pronoun=True),
        },
        # proper noun
        {"syn": "proper_noun(E1) -> /\\w+/", "sem": lambda token: Atom("name", E1, token)},
    ]
