from vrel.entity.Variable import Variable


def get_write_grammar():
    return [
        # sentences
        {
            "syn": "s() -> 'OK'",
            "if": "last_output('understood')",
        },
        {
            "syn": "s() -> 'So' opportunity(State)+'.'",
            "if": "last_output('explanation', Reasons), Reasons = goal(E1, State), State = whenever(drink(C1, E1, E2))",
        },
        {
            # what was lost, and what was needed because of that
            "syn": "s() -> loss(E2) 'and' 'so' need(State)+'.'",
            "if": "last_output('explanation', Reasons), Reasons = goal(E1, State), State = whenever(G1), provided(E1, G1, E2), end(C1, E2)",
        },
        {
            "syn": "s() -> 'Because' reasons(Reasons)+'.'",
            "if": "last_output('explanation', Reasons)",
        },
        {
            "syn": "s() -> consequence(Consequence)+'.'",
            "if": "last_output('consequences', Consequence)",
            "post": lambda sentence: sentence[0].upper() + sentence[1:],
        },
        {
            "syn": "s() -> happened(Consequence)+'.'",
            "if": "last_output('happened', Consequence)",
            "post": lambda sentence: sentence[0].upper() + sentence[1:],
        },
        {
            "syn": "s() -> method(Steps)+'.'",
            "if": "last_output('method', Steps)",
            "post": lambda sentence: sentence[0].upper() + sentence[1:],
        },
        {
            "syn": "s() -> possible(Goal)+'.'",
            "if": "last_output('possible', Goal)",
            "post": lambda sentence: sentence[0].upper() + sentence[1:],
        },
        {
            "syn": "s() -> 'I don\\'t know.'",
            "if": "last_output('unknown')",
        },
        {
            "syn": "opportunity(State) -> sub:desc(E1) 'could' 'enjoy' 'drinking' 'hot' 'coffee' 'whenever' wanted(E1)",
            "if": "State = whenever(drink(C1, E1, E2))",
        },
        {"syn": "wanted(E1) -> sub:desc(E1) 'wanted' 'to'"},
        {"syn": "loss(E1) -> sub:desc(E1) 'died'"},
        {
            "syn": "need(State) -> sub:desc(E1) 'needed' 'a' 'source' 'of' 'money'",
            "if": "State = whenever(have(C1, E1, 'money'))",
        },
        {
            "syn": "reasons(Reasons) -> reason(Reasons)",
            "list_element": Variable("Reasons"),
            "list_combine": lambda reasons: " and ".join(reasons),
        },
        {
            "syn": "reason(Explanation) -> sub:desc(E1) 'was' 'trying' 'to' 'get' 'the' 'treasure'",
            "if": "Explanation = goal(E1, Goal), Goal = have(Event, E1, E2), treasure(E2)",
        },
        {
            # someone else's action
            "syn": "reason(Explanation) -> sub:desc(E1) 'was' 'trying' 'to' 'prevent' obj:desc_object(E2) 'from' 'racing'",
            "if": "Explanation = goal(E1, Goal), Goal = not(race(Event, E2, E3))",
        },
        {
            "syn": "reason(Explanation) -> goal(Goal)",
            "if": "Explanation = goal(Holder, Goal)",
        },
        {
            "syn": "reason(Explanation) -> sub:desc(E1) 'failed' 'to' 'hand' 'in' 'an' 'assignment'",
            "if": "Explanation = fail(hand_in(Event, E1, E2))",
        },
        {
            # the plan that failed, and the plan that made it fail
            "syn": "reason(Explanation) -> sub:desc(E1) 'no' 'longer' 'had' 'enough' 'money' 'left' 'to' 'buy' 'one'",
            "if": "Explanation = fail(Plan1, Plan2), Plan1 = buy(C1, E1, N1), Plan2 = buy(C2, E2, N2)",
        },
        {
            "syn": "reason(Explanation) -> sub:desc(E1) 'refused'",
            "if": "Explanation = fail(Plan1, Plan2), Plan2 = decline(C1, E1, E2, E3)",
        },
        {
            "syn": "reason(Explanation) -> sub:desc(E1) 'didn\\'t' 'have' 'enough' literal(R1) 'to' aim(G1) 'and' aim(G2)",
            "if": "Explanation = conflict(R1, E1, E2, G1, E3, G2)",
        },
        # goals that could have been reached
        {
            "syn": "possible(Goal) -> sub:desc(E1) 'would' 'have' 'been' 'able' 'to' 'watch' 'the' literal(Noun)",
            "if": "Goal = goal(Holder, State), State = see(Event, E1, E2), resolve_noun(E2, Noun)",
        },
        {
            "syn": "possible(Goal) -> sub:desc(E1) 'might' 'have' 'passed' literal(Noun)",
            "if": "Goal = goal(Holder, State), State = pass(Event, E1, E2), resolve_noun(E2, Noun)",
        },
        {
            "syn": "possible(Goal) -> sub:desc(E1) 'might' 'have' 'won' 'the' 'race'",
            "if": "Goal = goal(Holder, State), State = win(Event, E1, E2)",
        },
        # aims: goals without a subject
        {
            "syn": "aim(Goal) -> 'get' 'a' literal(Noun)",
            "if": "Goal = have(Event, E1, Noun)",
        },
        {
            "syn": "aim(Goal) -> 'see' 'a' literal(Noun)",
            "if": "Goal = see(Event, E1, E2), resolve_noun(E2, Noun)",
        },
        {
            "syn": "aim(Goal) -> 'hand' 'in' 'an' 'assignment'",
            "if": "Goal = hand_in(Event, E1, E2)",
        },
        # consequences
        {
            "syn": "consequence(Consequence) -> state(State) 'which' 'enabled' action(Action)",
            "if": "Consequence = enabled(State, Action), State = have(Event, E1, 'gun')",
        },
        {
            "syn": "consequence(Consequence) -> 'this' 'enabled' action(Action)",
            "if": "Consequence = enabled(State, Action)",
        },
        {
            "syn": "consequence(Consequence) -> state(State)",
            "if": "Consequence = fulfilled(State)",
        },
        {
            "syn": "consequence(Consequence) -> goal(Goal) 'so' event(Action)",
            "if": "Consequence = caused(Goal, Action)",
        },
        {
            "syn": "consequence(Consequence) -> goal(Goal)",
            "if": "Consequence = caused(Goal)",
        },
        {
            "syn": "happened(Consequence) -> event(Action)",
            "if": "Consequence = enabled(State, Action)",
        },
        {
            "syn": "happened(Consequence) -> consequence(Consequence)",
        },
        # states
        {
            "syn": "state(State) -> sub:desc(E1) 'had' 'a' 'weapon'",
            "if": "State = have(Event, E1, 'gun')",
        },
        {
            "syn": "state(State) -> sub:desc(E1) 'had' 'some' 'money'",
            "if": "State = have(Event, E1, 'money')",
        },
        # goals
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'wanted' 'to' 'know' 'where' 'a' 'restaurant' 'was'",
            "if": "Goal = know(Event, E1, location('restaurant'))",
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'wanted' 'to' 'know' 'where' was(E1)",
            "if": "Goal = know(Event, E1, location(E2))",
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'wanted' 'to' 'get' 'to' 'a' 'restaurant'",
            "if": "Goal = be_at(Event, E1, 'restaurant')",
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'wanted' 'to' 'prevent' obj:desc_object(E2) 'from' 'knowing' 'where' was(E1)",
            "if": "Goal = not(know(Event, E2, location(E1)))",
        },
        {
            "syn": "was(E1) -> sub:desc(E1) 'was'",
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'wanted' 'to' 'get' 'someplace'",
            "if": "Goal = be_at(Event, E1, E2)",
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'wanted' 'to' 'rob' obj:desc_object(E2)",
            "if": "Goal = rob(Event, E1, E2)",
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'needed' 'to' 'get' 'some' 'money'",
            "if": "Goal = have(Event, E1, 'money')",
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'didn\\'t' 'want' 'to' 'get' 'hurt'",
            "if": "Goal = not(hurt(Event, E1))",
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'didn\\'t' 'want' 'to' 'get' 'caught'",
            "if": "Goal = not(caught(Event, E1))",
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'wanted' 'to' 'get' obj:possession(E2)",
            "if": "Goal = have(Event, E1, E2), bicycle(E2)",
        },
        {
            "syn": "goal(Goal) -> sub:desc(E1) 'wanted' 'to' 'keep' obj:possession(E2)",
            "if": "Goal = keep(Event, E1, E2, E3)",
        },
        {
            # the story tells when it would happen
            "syn": "goal(Goal) -> sub:desc(E1) 'was' 'afraid' lose(E1, E3) 'if' condition(C2)",
            "if": "Goal = not(lose(Event, E1, E3)), take_away(C1, E2, E3), if(C1, C2)",
        },
        {
            "syn": "lose(E1, E2) -> sub:desc(E1) 'was' 'going' 'to' 'lose' obj:possession(E2)",
        },
        {
            "syn": "condition(Event) -> sub:desc(E1) 'got' 'another' literal(Noun)",
            "if": "get(Event, E1, E2), resolve_noun(E2, Noun)",
        },
        # actions
        {
            "syn": "action(Action) -> obj:desc_object(E1) 'to' 'read' 'the' 'Michelin' 'Guide'",
            "if": "Action = read(Event, E1, E2)",
        },
        {
            "syn": "action(Action) -> obj:desc_object(E1) 'to' 'drive' 'somewhere'",
            "if": "Action = drive(Event, E1, E2, E3)",
        },
        {
            "syn": "action(Action) -> obj:desc_object(E1) 'to' ask(E1, E2, E3)",
            "if": "Action = ask(Event, E1, E2, E3)",
        },
        {
            "syn": "action(Action) -> obj:desc_object(E1) 'to' 'threaten' obj:desc_object(E2)",
            "if": "Action = threaten(Event, E1, E2)",
        },
        {
            "syn": "ask(sub:E1, E2, E3) -> 'ask' obj:desc_object(E2) iobj:desc_indirect_object(E3)",
        },
        {
            "syn": "action(Action) -> obj:desc_object(E1) 'to' request(E1, E2, E3)",
            "if": "Action = request(Event, E1, E2, E3)",
        },
        {
            "syn": "request(sub:E1, E2, E3) -> 'ask' obj:desc_object(E2) 'to' give(E2, E1, E3)",
        },
        {
            # not "him to give him his bicycle": that's hard to follow
            "syn": "give(sub:E1, E2, E3) -> 'give' iobj:desc_object(E2) obj:named_possession(E3)",
        },
        # methods
        {
            "syn": "method(Steps) -> plan(Steps)",
            "list_element": Variable("Steps"),
            "list_combine": lambda plans: " and ".join(plans),
        },
        # plans
        {
            "syn": "plan(Plan) -> sub:desc(E1) 'walked'",
            "if": "Plan = walk_away(Event, E1)",
        },
        {
            "syn": "plan(Plan) -> sub:desc(E1) 'got' 'a' 'gun'",
            "if": "Plan = obtain(Event, E1, 'gun')",
        },
        {
            "syn": "plan(Plan) -> sub:desc(E1) 'drove' 'over' 'to' obj:desc_object(E2)",
            "if": "Plan = use_vehicle(Event, E1, E2)",
        },
        {
            "syn": "plan(Plan) -> sub:desc(E1) 'walked' 'to' obl:possession(E2)",
            "if": "Plan = walk_to(Event, E1, E2), of(E2, E3)",
        },
        {
            "syn": "plan(Plan) -> sub:desc(E1) 'walked' 'to' obl:desc_object(E2)",
            "if": "Plan = walk_to(Event, E1, E2)",
        },
        # events
        {
            "syn": "event(Event) -> sub:desc(E1) 'asked' obj:desc_object(E2) 'to' tell(E2, E1, E3)",
            "if": "Event = ask(Action, E1, E2, E3)",
        },
        {
            "syn": "event(Event) -> sub:desc(E1) 'gave' iobj:desc_object(E3) 'the' 'money'",
            "if": "Event = give(Action, E1, E2, E3)",
        },
        {
            "syn": "event(Event) -> sub:desc(E1) 'threatened' obj:desc_object(E2)",
            "if": "Event = threaten(Action, E1, E2)",
        },
        {
            "syn": "event(Event) -> sub:desc(E1) 'left'",
            "if": "Event = leave(Action, E1)",
        },
        {
            "syn": "event(Event) -> sub:desc(E1) 'refused'",
            "if": "Event = refuse(Action, E1)",
        },
        {
            "syn": "tell(sub:E1, E2, E3) -> 'tell' obj:desc_object(E2) iobj:desc_indirect_object(E3)",
        },
        # subjects
        {
            "syn": "desc(E1) -> 'she'",
            "if": "check_pronoun(E1, E2, female(E2))",
        },
        {
            "syn": "desc(E1) -> 'he'",
            "if": "check_pronoun(E1, E2, male(E2))",
        },
        {
            "syn": "desc(E1) -> literal(Name)",
            "if": "resolve_name(E1, Name)",
        },
        {
            "syn": "desc(E1) -> 'the' 'farmer'",
            "if": "farmer(E1)",
        },
        {
            "syn": "desc(E1) -> 'the' 'shopkeeper'",
            "if": "owner(E1)",
        },
        {
            "syn": "desc(E1) -> 'they'",
        },
        {
            "syn": "desc_object(E1) -> 'her'",
            "if": "check_pronoun(E1, E2, female(E2))",
        },
        {
            "syn": "desc_object(E1) -> 'him'",
            "if": "check_pronoun(E1, E2, male(E2))",
        },
        {
            "syn": "desc_object(E1) -> literal(Name)",
            "if": "resolve_name(E1, Name)",
        },
        {
            "syn": "desc_object(E1) -> 'the' 'farmer'",
            "if": "farmer(E1)",
        },
        {
            "syn": "desc_object(E1) -> 'the' 'liquor' 'store'",
            "if": "liquor_store(E1)",
        },
        {
            "syn": "desc_object(E1) -> 'the' 'shopkeeper'",
            "if": "owner(E1)",
        },
        {
            "syn": "desc_object(E1) -> 'the' 'dragon'",
            "if": "dragon(E1)",
        },
        {
            "syn": "desc_object(E1) -> 'someone'",
        },
        # possessions
        {
            "syn": "possession(E1) -> possessor(E2, Noun) literal(Noun)",
            "if": "of(E1, E2), resolve_noun(E1, Noun)",
        },
        {
            "syn": "possessor(E1, Noun) -> 'his'",
            # the reader looks for someone who owns such a thing
            "if": "check_pronoun(E1, E2, (male(E2), owns(E2, Noun)))",
        },
        {
            "syn": "possessor(E1, Noun) -> 'her'",
            "if": "check_pronoun(E1, E2, (female(E2), owns(E2, Noun)))",
        },
        {
            "syn": "possessor(E1, Noun) -> possessor_name(E1)",
        },
        {
            "syn": "named_possession(E1) -> possessor_name(E2) literal(Noun)",
            "if": "of(E1, E2), resolve_noun(E1, Noun)",
        },
        {
            "syn": "possessor_name(E1) -> literal(Name)+'\\'s'",
            "if": "resolve_name(E1, Name)",
        },
        # indirect objects
        {
            "syn": "desc_indirect_object(E1) -> 'where' event(Event)",
            "if": "where(E1, Event)",
        },
        {
            "syn": "desc_indirect_object(E1) -> 'something'",
        },
        {
            "syn": "event(Event) -> sub:desc(E1) 'was'",
            "if": "be(Event, E1)",
        },
    ]
