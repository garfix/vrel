restaurant_guide(E1) :- michelin_guide(E1).
book(E1) :- michelin_guide(E1).

go_over(C1, E1) :- pull_over(C1, E1).

go(C1, E1) :- walk(C1, E1).

to(C1, E2) :- into(C1, E2).

# a threat is not told; it is a plan that the listener recognizes
threaten(C1, E1, E2) :- plan(threaten(C1, E1, E2)).

# what someone may respond to
demand(C1, E1, E2, E3) :- plan(request(C1, E1, E2, E3)).
demand(C1, E1, E2, E3) :- plan(bargain(C1, E1, E2, E3)).
danger(C1, E1, E2, E3) :- plan(force(C1, E1, E2, E3)).

crime(C1, E1) :- threaten(C1, E1, E2).
offence(C1, E1) :- go_through(C1, E1, E2), red_light(E2).

# an offer is not told either
offer(C1, E1, E3, E2) :- plan(dissuade(C1, E1, E2, E3)).


tell(X, B, C, D) :- ask(Y, C, B, D).


female(`person:Willa`).
person(`person:Willa`).

male(`person:John`).
person(`person:John`).

male(`person:Bill`).
person(`person:Bill`).

thing(E1) :- bicycle(E1).
several(E1) :- tickets(E1).

# the nouns for things
resolve_noun(E1, 'bicycle') :- bicycle(E1).
resolve_noun(E1, 'car') :- car(E1).
resolve_noun(E1, 'license') :- license(E1).
resolve_noun(E1, 'summons') :- summons(E1).
resolve_noun(E1, 'summons') :- violation(E1).

# someone owns a thing with this noun
owns(E1, Noun) :- of(E2, E1), resolve_noun(E2, Noun).

# an assumption that is necessary in this story
male(E1) :- farmer(E1).
male(E1) :- cop(E1).

# the effects of plans

have(C1, E1, E2) :- plan(obtain(C2, E1, E2)).
have(C1, E1, E2) :- plan(take(C2, E1, E2)).
have(C1, E2, E3) :- plan(comply(C2, E1, E2, E3)).
have(C1, E2, E3) :- plan(yield(C2, E1, E2, E3)).
receive(C1, E2, E3, E1) :- plan(accept(C2, E2, E1, E3)).
keep(C1, E1, E3, E2) :- plan(decline(C2, E1, E2, E3)).
be_near(C1, E1, E2) :- plan(approach(C2, E1, E2)).
be_near(C1, E1, E2) :- plan(use_vehicle(C2, E1, E2)).
be_in(C1, E1, E2) :- plan(walk_to(C2, E1, E2)).
be_away(C1, E1) :- plan(walk_away(C2, E1)).
see(C1, E1, E2) :- plan(watch(C2, E1, E2)).
hand_in(C1, E1, E2) :- plan(write(C2, E1, E2)).

# plans that make another plan fail

fail(request(C1, E1, E2, E3)) :- plan(decline(C2, E2, E1, E3)).
fail(bargain(C1, E1, E2, E3)) :- plan(decline(C2, E2, E1, E3)).
fail(stop(C1, E2, E1)) :- plan(accept(C2, E2, E1, E3)).
# watching something takes the time that is needed to write the paper
fail(write(C1, E1, E3)) :- plan(watch(C2, E1, E2)), paper(E3), due(E3, 'next day').

# ways to perform an action

go(C1, E1) :- plan(walk_to(C2, E1, E2)).
get_into(C1, E1, E2) :- plan(walk_to(C2, E1, E2)).
go_over(C1, E1) :- plan(use_vehicle(C2, E1, E2)).
leave(C1, E1) :- plan(walk_away(C2, E1)).

# themes: goals that need no explanation

theme(be_at(C1, E1, E2)).
theme(pass(C1, E1, E2)).
