restaurant_guide(E1) :- michelin_guide(E1).
book(E1) :- michelin_guide(E1).

go_over(C1, E1) :- pull_over(C1, E1).

go(C1, E1) :- walk(C1, E1).

to(C1, E2) :- into(C1, E2).

# a threat is not told; it is a plan that the listener recognizes
threaten(C1, E1, E2) :- plan(threaten(C1, E1, E2)).
threaten(C1, E1, E2) :- plan(force(C1, E1, E2, _)).

# to have a goal is to want something; so a question about what someone wanted can be about a goal
want(_, E1, C2) :- goal(E1, see(C2, E1, _)).
watch(C1, E1, E2) :- goal(E1, see(C1, E1, E2)).
need(C1, E1, E2) :- goal(E1, have(C1, E1, E2)).

# to damage something is to break it
break(C1, E1, E2) :- plan(damage(C1, E1, E2)).

car_part(E1) :- ignition_wire(E1).

# to tell or say something
express(C1, E1, C2) :- tell(C1, E1, _, C2).
express(C1, E1, C2) :- say(C1, E1, C2).

# what someone may respond to
demand(C1, E1, E2, E3) :- plan(request(C1, E1, E2, E3)).
demand(C1, E1, E2, E3) :- plan(bargain(C1, E1, E2, E3)).
danger(C1, E1, E2, E3) :- plan(force(C1, E1, E2, E3)).

crime(C1, E1) :- threaten(C1, E1, _).
offence(C1, E1) :- go_through(C1, E1, E2), red_light(E2).

# an offer is not told either
offer(C1, E1, E3, E2) :- plan(dissuade(C1, E1, E2, E3)).


tell(_, B, C, D) :- ask(_, C, B, D).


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

have(_, E1, E2) :- plan(obtain(_, E1, E2)).
have(_, E1, E2) :- plan(take(_, E1, E2)).
have(_, E2, E3) :- plan(comply(_, _, E2, E3)).
have(_, E2, E3) :- plan(yield(_, _, E2, E3)).
receive(_, E2, E3, E1) :- plan(accept(_, E2, E1, E3)).
keep(_, E1, E3, E2) :- plan(decline(_, E1, E2, E3)).
be_near(_, E1, E2) :- plan(approach(_, E1, E2)).
be_near(_, E1, E2) :- plan(use_vehicle(_, E1, E2)).
be_in(_, E1, E2) :- plan(walk_to(_, E1, E2)).
be_away(_, E1) :- plan(walk_away(_, E1)).
see(_, E1, E2) :- plan(watch(_, E1, E2)).
hand_in(_, E1, E2) :- plan(write(_, E1, E2)).
broken(_, E2) :- plan(damage(_, _, E2)).
have(_, E1, N1) :- plan(buy(_, E1, N1)).
have(_, E1, N1) :- plan(steal(_, E1, N1)).

# plans that make another plan fail

fail(request(_, E1, E2, E3)) :- plan(decline(_, E2, E1, E3)).
fail(bargain(_, E1, E2, E3)) :- plan(decline(_, E2, E1, E3)).
fail(stop(_, E2, E1)) :- plan(accept(_, E2, E1, _)).
fail(race(_, E2, _)) :- plan(damage(_, _, E4)), car_part(E4), of(E4, E2).

# the resources that plans need, whose resources these are, and what they are used for

needs(watch(_, E1, E2), 'time', E1, E2).
needs(write(_, E1, E2), 'time', E1, E2).
needs(buy(_, E1, N1), 'money', E1, N1).
# an assumption: there is one television, that everyone in the story shares
needs(watch(_, _, E2), 'television', 'everyone', E2).
needs(race(_, E1, E2), 'first place', E2, E1).
needs(take(_, E1, E2), 'possession', E2, E1).
needs(protect(_, E1, E2), 'possession', E2, E1).

# the resources that there is not enough of

short('time', E1) :- have(_, E1, E2), due(E2, 'next day').
short('money', E1) :- money_for_one(_, E1).
# it shows one program at a time
short('television', 'everyone').
# a race has one winner
short('first place', E1) :- race(E1).
# only one can have it
short('possession', E1) :- treasure(E1).

# people whose goals are in conflict are opponents, in the race or whatever else they need

opponent(E1, E2, E3) :- conflict(goal(E1, _), goal(E2, _), _, E3).
opponent(E1, E2, E3) :- conflict(goal(E2, _), goal(E1, _), _, E3).

# ways to perform an action

go(_, E1) :- plan(walk_to(_, E1, _)).
get_into(_, E1, E2) :- plan(walk_to(_, E1, E2)).
go_over(_, E1) :- plan(use_vehicle(_, E1, _)).
leave(_, E1) :- plan(walk_away(_, E1)).

# themes: goals that need no explanation

theme(be_at(_, _, _)).
theme(pass(_, _, _)).
theme(see(_, _, _)).
theme(win(_, _, _)).
theme(have(_, _, E2)) :- treasure(E2).
theme(keep(_, E1, E2, _)) :- guard(_, E1, E2).
# an assumption: who has just enough money to buy something, wants to have it
theme(have(_, E1, N1)) :- can_buy(_, E1, E2), resolve_noun(E2, N1).


# goal subsumption: the recurring goals that a subsumption state provides for

provides(have(_, E1, 'thermos'), drink(_, E1, E2)) :- hot(E2).
provides(have(_, E1, E2), have(_, E1, 'money')) :- job(E2).
provides(be_married(_, E1, _), have(_, E1, 'money')).

married_to(E1, E2) :- be_married(_, E1, E2).
married_to(E1, E2) :- be_married(_, E2, E1).

# provided(Person, Goal, Other): this goal was provided for, as long as the other was there

provided(E1, G1, E2) :- married_to(E1, E2), provides(be_married(_, E1, E2), G1).

# what ends such a state
end(C1, E1) :- die(C1, E1).


# what someone sees, without taking part in it

witness(E1, walk_to(_, _, E3)) :- owner(E1), liquor_store(E3).
witness(E1, walk_away(_, _)) :- owner(E1).
# what happens to your things
witness(E1, damage(_, _, E3)) :- of(E3, E1).

# the narrator of a story is "I", and not "he" or "she"

narrator(E1) :- last_output('story', E1, Steps).
other(E1) :- not(narrator(E1)).

# an assumption: who is not called by name, doesn't know the others

stranger(_) :- narrator(E2), not(resolve_name(E2, Name)).
