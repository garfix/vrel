restaurant_guide(E1) :- michelin_guide(E1).
book(E1) :- michelin_guide(E1).

go_over(C1, E1) :- pull_over(C1, E1).

go(C1, E1) :- walk(C1, E1).

to(C1, E2) :- into(C1, E2).

# a threat is not told; it is a plan that the listener recognizes
threaten(C1, E1, E2) :- plan(threaten(C1, E1, E2)).
threaten(C1, E1, E2) :- plan(force(C1, E1, E2, E3)).

# to have a goal is to want something; so a question about what someone wanted can be about a goal
want(C1, E1, C2) :- goal(E1, see(C2, E1, E2)).
watch(C1, E1, E2) :- goal(E1, see(C1, E1, E2)).
need(C1, E1, E2) :- goal(E1, have(C1, E1, E2)).

# to damage something is to break it
break(C1, E1, E2) :- plan(damage(C1, E1, E2)).

car_part(E1) :- ignition_wire(E1).

# to tell or say something
express(C1, E1, C2) :- tell(C1, E1, E2, C2).
express(C1, E1, C2) :- say(C1, E1, C2).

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

female(`person:Mary`).
person(`person:Mary`).

male(`person:John`).
person(`person:John`).

male(`person:Bill`).
person(`person:Bill`).

thing(E1) :- bicycle(E1).
thing(E1) :- treasure(E1).
several(E1) :- tickets(E1).

# the nouns for things
resolve_noun(E1, 'bicycle') :- bicycle(E1).
resolve_noun(E1, 'car') :- car(E1).
resolve_noun(E1, 'treasure') :- treasure(E1).
resolve_noun(E1, 'thermos') :- thermos(E1).
resolve_noun(E1, 'ignition wire') :- ignition_wire(E1).
resolve_noun(E1, 'license') :- license(E1).
resolve_noun(E1, 'summons') :- summons(E1).
resolve_noun(E1, 'summons') :- violation(E1).
resolve_noun(E1, 'stereo') :- stereo(E1).
resolve_noun(E1, 'television') :- television(E1).
resolve_noun(E1, 'football game') :- football_game(E1).
resolve_noun(E1, 'ballet') :- ballet(E1).
resolve_noun(E1, 'civics') :- civics(E1).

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
broken(C1, E2) :- plan(damage(C2, E1, E2)).
have(C1, E1, N1) :- plan(buy(C2, E1, N1)).
have(C1, E1, N1) :- plan(steal(C2, E1, N1)).

# plans that make another plan fail

fail(request(C1, E1, E2, E3)) :- plan(decline(C2, E2, E1, E3)).
fail(bargain(C1, E1, E2, E3)) :- plan(decline(C2, E2, E1, E3)).
fail(stop(C1, E2, E1)) :- plan(accept(C2, E2, E1, E3)).
fail(race(C1, E2, E3)) :- plan(damage(C2, E1, E4)), car_part(E4), of(E4, E2).

# the resources that plans need, whose resources these are, and what they are used for

needs(watch(C1, E1, E2), 'time', E1, E2).
needs(write(C1, E1, E2), 'time', E1, E2).
needs(buy(C1, E1, N1), 'money', E1, N1).
# an assumption: there is one television, that everyone in the story shares
needs(watch(C1, E1, E2), 'television', 'everyone', E2).
needs(race(C1, E1, E2), 'first place', E2, E1).
needs(take(C1, E1, E2), 'possession', E2, E1).
needs(protect(C1, E1, E2), 'possession', E2, E1).

# the resources that there is not enough of

short('time', E1) :- have(C1, E1, E2), due(E2, 'next day').
short('money', E1) :- money_for_one(C1, E1).
# it shows one program at a time
short('television', 'everyone').
# a race has one winner
short('first place', E1) :- race(E1).
# only one can have it
short('possession', E1) :- treasure(E1).

# people whose goals are in conflict are opponents, in the race or whatever else they need

opponent(E1, E2, E3) :- conflict(R1, E3, E1, G1, E2, G2).
opponent(E1, E2, E3) :- conflict(R1, E3, E2, G2, E1, G1).

# ways to perform an action

go(C1, E1) :- plan(walk_to(C2, E1, E2)).
get_into(C1, E1, E2) :- plan(walk_to(C2, E1, E2)).
go_over(C1, E1) :- plan(use_vehicle(C2, E1, E2)).
leave(C1, E1) :- plan(walk_away(C2, E1)).

# themes: goals that need no explanation

theme(be_at(C1, E1, E2)).
theme(pass(C1, E1, E2)).
theme(see(C1, E1, E2)).
theme(win(C1, E1, E2)).
theme(have(C1, E1, E2)) :- treasure(E2).
theme(keep(C1, E1, E2, E3)) :- guard(C2, E1, E2).
# an assumption: who has just enough money to buy something, wants to have it
theme(have(C1, E1, N1)) :- can_buy(C2, E1, E2), resolve_noun(E2, N1).


# goal subsumption: the recurring goals that a subsumption state provides for

provides(have(C1, E1, 'thermos'), drink(C2, E1, E2)) :- hot(E2).
provides(have(C1, E1, E2), have(C2, E1, 'money')) :- job(E2).
provides(be_married(C1, E1, E2), have(C2, E1, 'money')).

married_to(E1, E2) :- be_married(C1, E1, E2).
married_to(E1, E2) :- be_married(C1, E2, E1).

# provided(Person, Goal, Other): this goal was provided for, as long as the other was there

provided(E1, G1, E2) :- married_to(E1, E2), provides(be_married(C1, E1, E2), G1).

# what ends such a state
end(C1, E1) :- die(C1, E1).


# what someone sees, without taking part in it

witness(E1, walk_to(C1, E2, E3)) :- owner(E1), liquor_store(E3).
witness(E1, walk_away(C1, E2)) :- owner(E1).
# what happens to your things
witness(E1, damage(C1, E2, E3)) :- of(E3, E1).

# the narrator of a story is "I", and not "he" or "she"

narrator(E1) :- last_output('story', E1, Steps).
other(E1) :- not(narrator(E1)).

# an assumption: who is not called by name, doesn't know the others

stranger(E1) :- narrator(E2), not(resolve_name(E2, Name)).
