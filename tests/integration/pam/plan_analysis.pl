# John was lost.

goal(E1, know(C1, E1, location(L1))) => plan() => goal(E1, be_at(C1, E1, L2)).
lost(C1, E1) -> plan(ask(C2, E1, E2, location(L1))) => goal(E1, know(C2, E1, location(L1))).

# He pulled over to a farmer standing by the side of the road.

goal(E1, be_near(C1, E1, E2)) => plan(ask(C2, E1, E2, F1)) => goal(E1, know(C3, E1, F1)).
plan(use_vehicle(C1, E1, E2)) => goal(E1, be_near(C2, E1, E2)).
pull_over(C1, E1), to(C1, E2) => plan(use_vehicle(C2, E1, E2)).

# He asked him where he was.

plan(ask(C1, E1, E2, F1)) => goal(E1, know(C2, E1, F1)).
ask(C1, E1, E2, F1) => plan(ask(C1, E1, E2, F1)).


# Willa was hungry.

goal(E1, not(hungry(C1, E1))) => hungry(C2, E1).
plan(eat_out(C1, E1, E2)) => goal(E1, not(hungry(C2, E1))).
goal(E1, be_at(C1, E1, 'restaurant')) => plan(eat_out(C2, E1, E2)).

# She picked up the Michelin Guide

goal(E1, know(C1, E1, location('restaurant'))) => goal(E1, be_at(C2, E1, 'restaurant')).
# reading a book tells what it is about
plan(read(C1, E1, E2)), restaurant_guide(E2) => goal(E1, know(C2, E1, location('restaurant'))).
goal(E1, have(C1, E1, E2)), book(E2) => plan(read(C2, E1, E2)).
plan(take(C1, E1, E2)) => goal(E1, have(C2, E1, E2)).
pick_up(C1, E1, E2) => plan(take(C2, E1, E2)).

# and got into her car.

# [E3] is the destination
plan(drive(C1, E1, E2, E3)) => goal(E1, be_at(C2, E1, E3)).
goal(E1, be_in(C1, E1, E2)), car(E2) => plan(drive(C2, E1, E2, E3)).
get_into(C1, E1, E2) => plan(walk_to(C2, E1, E2)).


# John wanted money.

goal(E1, have(C1, E1, 'money')) => want(C2, E1, E2), money(E2).
goal(E1, rob(C1, E1, E2)) => goal(E1, have(C2, E1, 'money')).

# He got a gun and walked into the liquor store.

# a gun makes it possible to threaten someone
goal(E1, have(C1, E1, 'gun')) => plan(threaten(C2, E1, E3)) => goal(E1, rob(C4, E1, E2)).
plan(obtain(C1, E1, 'gun')) => goal(E1, have(C2, E1, 'gun')).
get(C1, E1, E2), gun(E2) => plan(obtain(C2, E1, 'gun')).

# being in the store is needed for some plan to rob it
goal(E1, be_in(C1, E1, E2)) => plan() => goal(E1, rob(C2, E1, E2)).
plan(walk_to(C1, E1, E2)) => goal(E1, be_in(C2, E1, E2)).
walk(C1, E1), into(C1, E2) => plan(walk_to(C2, E1, E2)).

# He told the owner he wanted some money.

tell(C1, E1, E2, C2), want(C2, E1, E3), money(E3) => plan(threaten(C3, E1, E2)).

# The owner gave John the money

# the consequent is an event, so it is the cause of the goal, not its purpose
goal(E2, not(hurt(C1, E2))) => threaten(C2, E1, E2).
plan(comply(C1, E1, E3, E4)) => goal(E1, not(hurt(C2, E1))).
give(C1, E1, E2, E3), money(E2) => plan(comply(C2, E1, E3, 'money')).

# and John left.

# the cause is what John did himself
goal(E1, not(caught(C1, E1))) => crime(C2, E1).
plan(escape(C1, E1)) => goal(E1, not(caught(C2, E1))).
goal(E1, be_away(C1, E1)) => plan(escape(C2, E1)).
# walking is the default; place rules for more specific ways to leave below this one
plan(walk_away(C1, E1)) => goal(E1, be_away(C2, E1)).
leave(C1, E1) => plan(walk_away(C2, E1)).


# John wanted Bill's bicycle.

goal(E1, have(C1, E1, E3)) => want(C2, E1, E3), bicycle(E3).

# He walked over to Bill

# being near someone is needed for some plan to get something from them
goal(E1, be_near(C1, E1, E2)) => plan() => goal(E1, have(C2, E1, E3)).
plan(approach(C1, E1, E2)) => goal(E1, be_near(C2, E1, E2)).
walk_over(C1, E1), to(C1, E2) => plan(approach(C2, E1, E2)).

# and asked him if he would give it to him.

# the goal tells who gives it to whom
plan(request(C1, E1, E2, E3)) => goal(E1, have(C2, E1, E3)).
ask(C1, E1, E2, C2), give(C2, E2, E3, E1) => plan(request(C3, E1, E2, E3)).

# Bill refused.

goal(E2, keep(C1, E2, E3, E1)) => demand(C2, E1, E2, E3).
plan(decline(C1, E2, E1, E3)) => goal(E2, keep(C2, E2, E3, E1)).
refuse(C1, E2) => plan(decline(C2, E2, E1, E3)).

# John told Bill he would give him five dollars for it

plan(bargain(C1, E1, E2, E3)) => goal(E1, have(C2, E1, E3)).
tell(C1, E1, E2, C2), give(C2, E1, E4, E2), for(E4, E3) => plan(bargain(C3, E1, E2, E3)).

# John told Bill he would break his arm if he didn't let him have it.

plan(force(C1, E1, E2, E3)) => goal(E1, have(C2, E1, E3)).
tell(C1, E1, E2, C2), break(C2, E1, E4), of(E4, E2), if(C2, C3), give(C3, E2, E3, E1) => plan(force(C4, E1, E2, E3)).

# Bill let John have the bicycle.

goal(E2, not(hurt(C1, E2))) => danger(C2, E1, E2, E3).
plan(yield(C1, E2, E1, E3)) => goal(E2, not(hurt(C2, E2))).
give(C1, E2, E3, E1), bicycle(E3) => plan(yield(C2, E2, E1, E3)).


# John went through a red light and was pulled over by a cop.

goal(E2, fine(C1, E2, E1)) => offence(C2, E1).
plan(stop(C1, E2, E1)) => goal(E2, fine(C2, E2, E1)).
stop(C1, E2, E1), cop(E2) => plan(stop(C2, E2, E1)).

# He was told that if he got another violation, his license would be taken away.

goal(E1, not(lose(C1, E1, E3))) => tell(C2, E4, E1, C3), take_away(C3, E5, E3), of(E3, E1).

# He told the cop that he would give them to him if he would forget the whole incident.

# a fine has worse consequences, if there was a warning that a violation would lead to these
goal(E1, not(fine(C1, E2, E1))), take_away(C3, E4, E3), if(C3, C4), get(C4, E1, E5), violation(E5)
    => goal(E1, not(lose(C2, E1, E3))).
plan(dissuade(C1, E1, E2, E3)) => goal(E1, not(fine(C2, E2, E1))).
tell(C1, E1, E2, C2), give(C2, E1, E3, E2), if(C2, C3), forget(C3, E2, E4) => plan(dissuade(C4, E1, E2, E3)).

# He took John's tickets

goal(E2, receive(C1, E2, E3, E1)) => offer(C2, E1, E3, E2).
plan(accept(C1, E2, E1, E3)) => goal(E2, receive(C2, E2, E3, E1)).
take(C1, E2, E3) => plan(accept(C2, E2, E1, E3)).


# John wanted to watch the football game,

want(C1, E1, C2), watch(C2, E1, E2) -> plan(watch(C3, E1, E2)) => goal(E1, see(C4, E1, E2)).
# who says that they want something, wants it
express(C1, E1, C2), want(C2, E1, C3), watch(C3, E1, E2) -> plan(watch(C4, E1, E2)) => goal(E1, see(C5, E1, E2)).
plan(watch(C1, E1, E2)) => goal(E1, see(C2, E1, E2)).
watch(C1, E1, E2) => plan(watch(C2, E1, E2)).
put_on(C1, E1, E2), channel(E2) => plan(watch(C2, E1, E3)).

# but he had a paper due the next day.

# handing in the paper is needed to pass the course
goal(E1, hand_in(C1, E1, E2)) => goal(E1, pass(C2, E1, E3)).
have(C1, E1, E2), paper(E2), due(E2, T1) -> plan(write(C2, E1, E2)) => goal(E1, hand_in(C3, E1, E2)).
plan(write(C1, E1, E2)) => goal(E1, hand_in(C2, E1, E2)).
write(C1, E1, E2), paper(E2) => plan(write(C2, E1, E2)).

# John failed civics.

# the consequent is a failure, so it is the cause of the event
fail_course(C1, E1, E2) => fail(pass(C2, E1, E2)).


# two goals are in conflict, because there is not enough of something

goal(E1, have_more(C1, R1, E1)) => conflict(R1, E1, E2, G1, E3, G2).
plan(extend_deadline(C1, E1)) => goal(E1, have_more(C2, 'time', E1)).
ask_for(C1, E1, E2), extension(E2) => plan(extend_deadline(C2, E1)).
plan(earn(C1, E1)) => goal(E1, have_more(C2, 'money', E1)).
take(C1, E1, E2), job(E2) => plan(earn(C2, E1)).


# John had just enough money to buy either a stereo or a television

# the goal is to have a television, not a specific one
can_buy(C1, E1, E2), resolve_noun(E2, N1) -> plan(buy(C2, E1, N1)) => goal(E1, have(C3, E1, N1)).

# John bought a stereo and stole a television set.

plan(buy(C1, E1, N1)) => goal(E1, have(C2, E1, N1)).
buy(C1, E1, E2), resolve_noun(E2, N1) => plan(buy(C2, E1, N1)).
plan(steal(C1, E1, N1)) => goal(E1, have(C2, E1, N1)).
steal(C1, E1, E2), resolve_noun(E2, N1) => plan(steal(C2, E1, N1)).


# John wanted to win the stockcar race. Bill also wanted to win the stockcar race.

want(C1, E1, C2), win(C2, E1, E2) -> plan(race(C3, E1, E2)) => goal(E1, win(C4, E1, E2)).

# Before the race John cut Bill's ignition wire.

# prevent the plan of an opponent
goal(E1, not(race(C1, E2, E3))) => opponent(E1, E2, E3).
# you need a working car to race
goal(E1, broken(C1, E4)), car_part(E4), of(E4, E2) => goal(E1, not(race(C2, E2, E3))).
plan(damage(C1, E1, E2)) => goal(E1, broken(C2, E2)).
cut(C1, E1, E2) => plan(damage(C2, E1, E2)).


# John wanted to get the treasure, but it was guarded by a dragon.

want(C1, E1, C2), get(C2, E1, E2), treasure(E2) -> plan(take(C3, E1, E2)) => goal(E1, have(C4, E1, E2)).
plan(protect(C1, E1, E2)) => goal(E1, keep(C2, E1, E2, E3)).
guard(C1, E1, E2) => plan(protect(C2, E1, E2)).

# John walked over to the treasure quietly.

# an opponent can only act on what they know
goal(E1, not(know(C1, E2, location(E1)))) => opponent(E1, E2, E3).
# who hears someone, knows where they are
goal(E1, not(hear(C1, E2, E1))) => goal(E1, not(know(C2, E2, location(E1)))).
plan(keep_quiet(C1, E1)) => goal(E1, not(hear(C2, E2, E1))).
quiet(C1, E1) => plan(keep_quiet(C2, E1)).


# goal subsumption: a lasting state provides for a recurring goal

goal(E1, have(C1, E1, E2)), provides(have(C1, E1, E2), G1) => goal(E1, whenever(G1)).
# who loses what provided for a goal, needs something else for it
goal(E1, whenever(G1)), provided(E1, G1, E2) => end(C1, E2).

# John loved drinking hot coffee. He bought a thermos.

goal(E1, whenever(drink(C1, E1, E2))) => love(C2, E1, C3), drink(C3, E1, E2).

# Mary had to get a job.

get(C1, E1, E2), must(C1), job(E2) -> plan(obtain(C3, E1, E2)) => goal(E1, have(C4, E1, E2)).
