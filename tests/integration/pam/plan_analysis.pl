# She picked up the Michelin Guide

# [['is', ['actor', '?x'], ['state', ['hunger', ['val', '?n']]]], ['pos-val', '?n']],
# [['goal', ['planner', '?x'], ['objective', ['is', ['actor', '?x'], ['state', ['hunger', ['val', [0]]]]]]]]
goal(not(hungry(E1))) => hungry(C1, E1).

# [['goal', ['planner', '?x'], ['objective', ['is', ['actor', '?x'], ['state', ['hunger', ['val', [0]]]]]]]],
# [['do-$restaurant-plan', ['planner', '?x'], ['restaurant', '?y']]]
plan(do_restaurant(E1, E2)) => goal(not(hungry(E1))).

# [['do-$restaurant-plan', ['planner', '?x'], ['restaurant', '?y']]],
# [['goal', ['planner', '?x'],
#             ['objective', ['prox', ['actor', '?x'], ['location', '?y']]]], ['isa', 'restaurant', '?y']]
goal(prox(S1, E1, 'restaurant')) => plan(do_restaurant(E1, E2)).

# [['goal', ['planner', '?x'], ['objective', ['prox', ['actor', '?x'], ['location', '?y']]]]],
# [['goal', ['planner', '?x'],
#           ['objective', ['know', ['actor', '?x'], ['fact', ['is', ['actor', '?y'], ['prox', '?z']]]]]]]
goal(know(E1, fact(distance(E2)))) => goal(prox(S1, E1, E2)).

# [['goal', ['planner', '?x'],
#             ['objective', ['know', ['actor', '?x'],
#                                     ['fact', ['is', ['actor', 'restaurant'], ['prox', '?z']]]]]]],
# [['read-plan', ['planner', '?x'], ['object', '?w']], ['isa', 'restaurant-guide', '?w']]
plan(read(S1, E1, E2), restaurant_guide(E2)) => goal(know(E1, fact(distance('restaurant')))).

# [['goal', ['planner', '?x'], ['objective', ['enjoyment', ['actor', '?x']]]]],
# [['read-plan', ['planner', '?x'], ['object', '?w']], ['isa', 'book', '?w']]
plan(read(S1, E1, E2)) => goal(enjoyment(E1)).

# [['read-plan', ['planner', '?x'], ['object', '?y']]],
# [['goal', ['planner', '?x'],
#             ['objective', ['poss', ['actor', '?x'], ['object', '?y']]]], ['isa', 'book', '?y']]
goal(possess(S1, E1, E2)) => plan(read(S1, E1, E2)).

# [['goal', ['planner', '?x'], ['objective', ['poss', ['actor', '?x'], ['object', '?y']]]]],
# [['take-plan', ['planner', '?x'], ['object', '?y']]]
plan(take(S1, E1, E2)) => goal(possess(S1, E1, E2)).

# [['take-plan', ['planner', '?x'], ['object', '?y']]],
# [['grasp', ['actor', '?x'], ['object', '?y']]]
grasp(S1, E1, E2) => plan(take(S1, E1, E2)).


# She got into her car

# [['goal', ['planner', '?x'], ['objective', ['prox', ['actor', '?x'], ['location', '?y']]]]],
# [['use-vehicle-plan', ['planner', '?x']]]
plan(use_vehicle(E1, 'car')) => goal(prox(S1, E1, E3)).

# [['use-vehicle-plan', ['planner', '?x'], ['object', '?y']]],
# [['goal', ['planner', '?x'],
#             ['objective', ['prox', ['actor', '?x'], ['location', '?y']]]], ['isa', 'car', '?y']]
goal(prox(S1, E1, 'car')) => plan(use_vehicle(E1, 'car')).

# [['goal', ['planner', '?x'], ['objective', ['prox', ['actor', '?x'], ['location', '?y']]]]],
# [['walk-plan', ['planner', '?x'], ['location', '?y']]]
plan(walk(S1, E1, E2)) => goal(prox(S2, E1, E2)).

# [['walk-plan', ['planner', '?x'], ['location', '?y']]],
# [['ptrans', ['actor', '?x'], ['object', '?x'], ['to', '?y']]]
get_into(S1, E1, E2), car(E2) => plan(walk(S1, E1, 'car')).



# John was lost.

goal(know(C1, E1, location(L1))) => plan() => goal(be_at(C1, E1, L2)).
lost(C1, E1) -> plan(ask(C2, E1, E2, location(L1))) => goal(know(C2, E1, location(L1))).

# He pulled over to a farmer standing by the side of the road.

goal(be_near(C1, E1, E2)) => plan(ask(C2, E1, E2, F1)) => goal(know(C3, E1, F1)).
plan(use_vehicle(C1, E1, E2)) => goal(be_near(C2, E1, E2)).
pull_over(C1, E1), to(C1, E2) => plan(use_vehicle(C2, E1, E2)).

# He asked him where he was.

plan(ask(C1, E1, E2, F1)) => goal(know(C2, E1, F1)).
ask(C1, E1, E2, F1) => plan(ask(C1, E1, E2, F1)).


# John wanted money.

goal(have(C1, E1, 'money')) => want(C2, E1, E2), money(E2).
goal(rob(C1, E1, E2)) => goal(have(C2, E1, 'money')).

# He got a gun and walked into the liquor store.

# a gun makes it possible to threaten someone
goal(have(C1, E1, 'gun')) => plan(threaten(C2, E1, E3)) => goal(rob(C4, E1, E2)).
plan(obtain(C1, E1, 'gun')) => goal(have(C2, E1, 'gun')).
get(C1, E1, E2), gun(E2) => plan(obtain(C2, E1, 'gun')).

# being in the store is needed for some plan to rob it
goal(be_in(C1, E1, E2)) => plan() => goal(rob(C2, E1, E2)).
plan(walk_to(C1, E1, E2)) => goal(be_in(C2, E1, E2)).
walk(C1, E1), into(C1, E2) => plan(walk_to(C2, E1, E2)).

# He told the owner he wanted some money.

tell(C1, E1, E2, C2), want(C2, E1, E3), money(E3) => plan(threaten(C3, E1, E2)).

# The owner gave John the money

# the consequent is an event, so it is the cause of the goal, not its purpose
goal(not(hurt(C1, E2))) => threaten(C2, E1, E2).
plan(comply(C1, E1, E3, E4)) => goal(not(hurt(C2, E1))).
give(C1, E1, E2, E3), money(E2) => plan(comply(C2, E1, E3, 'money')).

# and John left.

# the cause is what John did himself
goal(not(caught(C1, E1))) => crime(C2, E1).
plan(escape(C1, E1)) => goal(not(caught(C2, E1))).
goal(be_away(C1, E1)) => plan(escape(C2, E1)).
# walking is the default; place rules for more specific ways to leave below this one
plan(walk_away(C1, E1)) => goal(be_away(C2, E1)).
leave(C1, E1) => plan(walk_away(C2, E1)).



# know_location: goal(know(C1, E1, location(C2, E1, L1)))
# at_location: goal(be_at(C1, E1, L2))

# know_location => Plan => at_location.
# lost(C1, E1) => know_location.

# todo: options; note: these are just potential plans, they are only actuated when the link is made

# goal(be_near(C1, E1, E2)) => Plan[ ask(C2, E1, E2, F1) ] => goal(know(C3, E1, F1)).

