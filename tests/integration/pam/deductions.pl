grasp(C1, E1, E2) :- pick_up(C1, E1, E2).

restaurant_guide(E1) :- michelin_guide(E1).

go_over(C1, E1) :- pull_over(C1, E1).

go(C1, E1) :- walk(C1, E1).

to(C1, E2) :- into(C1, E2).

# a threat is not told; it is a plan that the listener recognizes
threaten(C1, E1, E2) :- plan(threaten(C1, E1, E2)).

crime(C1, E1) :- threaten(C1, E1, E2).


# todo: add `where()`?
tell(X, B, C, D) :- ask(Y, C, B, D).


female(`person:Willa`).
person(`person:Willa`).

male(`person:John`).
person(`person:John`).

# an assumption that is necessary in this story
male(E1) :- farmer(E1).

# the effects of plans

have(C1, E1, E2) :- plan(obtain(C2, E1, E2)).
have(C1, E2, E3) :- plan(comply(C2, E1, E2, E3)).
be_near(C1, E1, E2) :- plan(use_vehicle(C2, E1, E2)).
be_in(C1, E1, E2) :- plan(walk_to(C2, E1, E2)).
be_away(C1, E1) :- plan(walk_away(C2, E1)).

# ways to perform an action

go(C1, E1) :- plan(walk_to(C2, E1, E2)).
go_over(C1, E1) :- plan(use_vehicle(C2, E1, E2)).
leave(C1, E1) :- plan(walk_away(C2, E1)).
