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


# John wanted Bill's bicycle.

goal(have(C1, E1, E3)) => want(C2, E1, E3), bicycle(E3).

# He walked over to Bill

# being near someone is needed for some plan to get something from them
goal(be_near(C1, E1, E2)) => plan() => goal(have(C2, E1, E3)).
plan(approach(C1, E1, E2)) => goal(be_near(C2, E1, E2)).
walk_over(C1, E1), to(C1, E2) => plan(approach(C2, E1, E2)).

# and asked him if he would give it to him.

# the goal tells who gives it to whom
plan(request(C1, E1, E2, E3)) => goal(have(C2, E1, E3)).
ask(C1, E1, E2, C2), give(C2, E2, E3, E1) => plan(request(C3, E1, E2, E3)).

# Bill refused.

goal(keep(C1, E2, E3, E1)) => demand(C2, E1, E2, E3).
plan(decline(C1, E2, E1, E3)) => goal(keep(C2, E2, E3, E1)).
refuse(C1, E2) => plan(decline(C2, E2, E1, E3)).

# John told Bill he would give him five dollars for it

plan(bargain(C1, E1, E2, E3)) => goal(have(C2, E1, E3)).
tell(C1, E1, E2, C2), give(C2, E1, E4, E2), for(E4, E3) => plan(bargain(C3, E1, E2, E3)).

# John told Bill he would break his arm if he didn't let him have it.

plan(force(C1, E1, E2, E3)) => goal(have(C2, E1, E3)).
tell(C1, E1, E2, C2), break(C2, E1, E4), of(E4, E2), if(C2, C3), give(C3, E2, E3, E1) => plan(force(C4, E1, E2, E3)).

# Bill let John have the bicycle.

goal(not(hurt(C1, E2))) => danger(C2, E1, E2, E3).
plan(yield(C1, E2, E1, E3)) => goal(not(hurt(C2, E2))).
give(C1, E2, E3, E1), bicycle(E3) => plan(yield(C2, E2, E1, E3)).


# John went through a red light and was pulled over by a cop.

goal(fine(C1, E2, E1)) => offence(C2, E1).
plan(stop(C1, E2, E1)) => goal(fine(C2, E2, E1)).
stop(C1, E2, E1), cop(E2) => plan(stop(C2, E2, E1)).

# He was told that if he got another violation, his license would be taken away.

goal(not(lose(C1, E1, E3))) => tell(C2, E4, E1, C3), take_away(C3, E5, E3), of(E3, E1).

# He told the cop that he would give them to him if he would forget the whole incident.

# a fine may have worse consequences
goal(not(fine(C1, E2, E1))) => goal(not(lose(C2, E1, E3))).
plan(dissuade(C1, E1, E2, E3)) => goal(not(fine(C2, E2, E1))).
tell(C1, E1, E2, C2), give(C2, E1, E3, E2), if(C2, C3), forget(C3, E2, E4) => plan(dissuade(C4, E1, E2, E3)).

# He took John's tickets

goal(receive(C1, E2, E3, E1)) => offer(C2, E1, E3, E2).
plan(accept(C1, E2, E1, E3)) => goal(receive(C2, E2, E3, E1)).
take(C1, E2, E3) => plan(accept(C2, E2, E1, E3)).
