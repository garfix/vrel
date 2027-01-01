# John was lost.

goal(E1, know(C1, E1, location(L1))) => plan() => goal(E1, be_at(C1, E1, L2)).
lost(_, E1) -> plan(ask(C2, E1, E2, location(L1))) => goal(E1, know(C2, E1, location(L1))).

# He pulled over to a farmer standing by the side of the road.

goal(E1, be_near(_, E1, E2)) => plan(ask(_, E1, E2, F1)) => goal(E1, know(_, E1, F1)).
plan(use_vehicle(_, E1, E2)) => goal(E1, be_near(_, E1, E2)).
pull_over(C1, E1), to(C1, E2) => plan(use_vehicle(_, E1, E2)).

# He asked him where he was.

plan(ask(_, E1, E2, F1)) => goal(E1, know(_, E1, F1)).
ask(C1, E1, E2, F1) => plan(ask(C1, E1, E2, F1)).


# Willa was hungry.

goal(E1, not(hungry(_, E1))) => hungry(_, E1).
plan(eat_out(_, E1, E2)) => goal(E1, not(hungry(_, E1))).
goal(E1, be_at(_, E1, 'restaurant')) => plan(eat_out(_, E1, E2)).

# She picked up the Michelin Guide

goal(E1, know(_, E1, location('restaurant'))) => goal(E1, be_at(_, E1, 'restaurant')).
# reading a book tells what it is about
plan(read(_, E1, E2)), restaurant_guide(E2) => goal(E1, know(_, E1, location('restaurant'))).
goal(E1, have(_, E1, E2)), book(E2) => plan(read(_, E1, E2)).
plan(take(_, E1, E2)) => goal(E1, have(_, E1, E2)).
pick_up(_, E1, E2) => plan(take(_, E1, E2)).

# and got into her car.

# [E3] is the destination
plan(drive(_, E1, E2, E3)) => goal(E1, be_at(_, E1, E3)).
goal(E1, be_in(_, E1, E2)), car(E2) => plan(drive(_, E1, E2, E3)).
get_into(_, E1, E2) => plan(walk_to(_, E1, E2)).


# John wanted money.

goal(E1, have(_, E1, 'money')) => want(_, E1, E2), money(E2).
goal(E1, rob(_, E1, E2)) => goal(E1, have(_, E1, 'money')).

# He got a gun and walked into the liquor store.

# a gun makes it possible to threaten someone
goal(E1, have(_, E1, 'gun')) => plan(threaten(_, E1, E3)) => goal(E1, rob(_, E1, E2)).
plan(obtain(_, E1, 'gun')) => goal(E1, have(_, E1, 'gun')).
get(_, E1, E2), gun(E2) => plan(obtain(_, E1, 'gun')).

# being in the store is needed for some plan to rob it
goal(E1, be_in(_, E1, E2)) => plan() => goal(E1, rob(_, E1, E2)).
plan(walk_to(_, E1, E2)) => goal(E1, be_in(_, E1, E2)).
walk(C1, E1), into(C1, E2) => plan(walk_to(_, E1, E2)).

# He told the owner he wanted some money.

tell(_, E1, E2, C2), want(C2, E1, E3), money(E3) => plan(threaten(_, E1, E2)).

# The owner gave John the money

# the consequent is an event, so it is the cause of the goal, not its purpose
goal(E2, not(hurt(_, E2))) => threaten(_, E1, E2).
plan(comply(_, E1, E3, E4)) => goal(E1, not(hurt(_, E1))).
give(_, E1, E2, E3), money(E2) => plan(comply(_, E1, E3, 'money')).

# and John left.

# the cause is what John did himself
goal(E1, not(caught(_, E1))) => crime(_, E1).
plan(escape(_, E1)) => goal(E1, not(caught(_, E1))).
goal(E1, be_away(_, E1)) => plan(escape(_, E1)).
# walking is the default; place rules for more specific ways to leave below this one
plan(walk_away(_, E1)) => goal(E1, be_away(_, E1)).
leave(_, E1) => plan(walk_away(_, E1)).


# John wanted Bill's bicycle.

goal(E1, have(_, E1, E3)) => want(_, E1, E3), bicycle(E3).

# He walked over to Bill

# being near someone is needed for some plan to get something from them
goal(E1, be_near(_, E1, E2)) => plan() => goal(E1, have(_, E1, E3)).
plan(approach(_, E1, E2)) => goal(E1, be_near(_, E1, E2)).
walk_over(C1, E1), to(C1, E2) => plan(approach(_, E1, E2)).

# and asked him if he would give it to him.

# the goal tells who gives it to whom
plan(request(_, E1, E2, E3)) => goal(E1, have(_, E1, E3)).
ask(_, E1, E2, C2), give(C2, E2, E3, E1) => plan(request(_, E1, E2, E3)).

# Bill refused.

goal(E2, keep(_, E2, E3, E1)) => demand(_, E1, E2, E3).
plan(decline(_, E2, E1, E3)) => goal(E2, keep(_, E2, E3, E1)).
refuse(_, E2) => plan(decline(_, E2, E1, E3)).

# John told Bill he would give him five dollars for it

plan(bargain(_, E1, E2, E3)) => goal(E1, have(_, E1, E3)).
tell(_, E1, E2, C2), give(C2, E1, E4, E2), for(E4, E3) => plan(bargain(_, E1, E2, E3)).

# John told Bill he would break his arm if he didn't let him have it.

plan(force(_, E1, E2, E3)) => goal(E1, have(_, E1, E3)).
tell(_, E1, E2, C2), break(C2, E1, E4), of(E4, E2), if(C2, C3), give(C3, E2, E3, E1) => plan(force(_, E1, E2, E3)).

# Bill let John have the bicycle.

goal(E2, not(hurt(_, E2))) => danger(_, E1, E2, E3).
plan(yield(_, E2, E1, E3)) => goal(E2, not(hurt(_, E2))).
give(_, E2, E3, E1), bicycle(E3) => plan(yield(_, E2, E1, E3)).


# John went through a red light and was pulled over by a cop.

goal(E2, fine(_, E2, E1)) => offence(_, E1).
plan(stop(_, E2, E1)) => goal(E2, fine(_, E2, E1)).
stop(_, E2, E1), cop(E2) => plan(stop(_, E2, E1)).

# He was told that if he got another violation, his license would be taken away.

goal(E1, not(lose(_, E1, E3))) => tell(_, E4, E1, C3), take_away(C3, E5, E3), of(E3, E1).

# He told the cop that he would give them to him if he would forget the whole incident.

# a fine has worse consequences, if there was a warning that a violation would lead to these
goal(E1, not(fine(_, E2, E1))), take_away(C3, E4, E3), if(C3, C4), get(C4, E1, E5), violation(E5)
    => goal(E1, not(lose(_, E1, E3))).
plan(dissuade(_, E1, E2, E3)) => goal(E1, not(fine(_, E2, E1))).
tell(_, E1, E2, C2), give(C2, E1, E3, E2), if(C2, C3), forget(C3, E2, E4) => plan(dissuade(_, E1, E2, E3)).

# He took John's tickets

goal(E2, receive(_, E2, E3, E1)) => offer(_, E1, E3, E2).
plan(accept(_, E2, E1, E3)) => goal(E2, receive(_, E2, E3, E1)).
take(_, E2, E3) => plan(accept(_, E2, E1, E3)).


# John wanted to watch the football game,

want(_, E1, C2), watch(C2, E1, E2) -> plan(watch(_, E1, E2)) => goal(E1, see(_, E1, E2)).
# who says that they want something, wants it
express(_, E1, C2), want(C2, E1, C3), watch(C3, E1, E2) -> plan(watch(_, E1, E2)) => goal(E1, see(_, E1, E2)).
plan(watch(_, E1, E2)) => goal(E1, see(_, E1, E2)).
watch(_, E1, E2) => plan(watch(_, E1, E2)).
put_on(_, E1, E2), channel(E2) => plan(watch(_, E1, E3)).

# but he had a paper due the next day.

# handing in the paper is needed to pass the course
goal(E1, hand_in(_, E1, E2)) => goal(E1, pass(_, E1, E3)).
have(_, E1, E2), paper(E2), due(E2, T1) -> plan(write(_, E1, E2)) => goal(E1, hand_in(_, E1, E2)).
plan(write(_, E1, E2)) => goal(E1, hand_in(_, E1, E2)).
write(_, E1, E2), paper(E2) => plan(write(_, E1, E2)).

# John failed civics.

# the consequent is a failure, so it is the cause of the event
fail_course(_, E1, E2) => fail(pass(_, E1, E2)).


# someone may want more of something, because there is not enough of it for two goals

goal(E1, have_more(_, R1, E1)) => conflict(R1, E1, _, _, _, _).
plan(extend_deadline(_, E1)) => goal(E1, have_more(_, 'time', E1)).
ask_for(_, E1, E2), extension(E2) => plan(extend_deadline(_, E1)).
plan(earn(_, E1)) => goal(E1, have_more(_, 'money', E1)).
take(_, E1, E2), job(E2) => plan(earn(_, E1)).


# John had just enough money to buy either a stereo or a television

# the goal is to have a television, not a specific one
can_buy(_, E1, E2), resolve_noun(E2, N1) -> plan(buy(_, E1, N1)) => goal(E1, have(_, E1, N1)).

# John bought a stereo and stole a television set.

plan(buy(_, E1, N1)) => goal(E1, have(_, E1, N1)).
buy(_, E1, E2), resolve_noun(E2, N1) => plan(buy(_, E1, N1)).
plan(steal(_, E1, N1)) => goal(E1, have(_, E1, N1)).
steal(_, E1, E2), resolve_noun(E2, N1) => plan(steal(_, E1, N1)).


# John wanted to win the stockcar race. Bill also wanted to win the stockcar race.

want(_, E1, C2), win(C2, E1, E2) -> plan(race(_, E1, E2)) => goal(E1, win(_, E1, E2)).

# Before the race John cut Bill's ignition wire.

# prevent the plan of an opponent
goal(E1, not(race(_, E2, E3))) => opponent(E1, E2, E3).
# you need a working car to race
goal(E1, broken(_, E4)), car_part(E4), of(E4, E2) => goal(E1, not(race(_, E2, E3))).
plan(damage(_, E1, E2)) => goal(E1, broken(_, E2)).
cut(_, E1, E2) => plan(damage(_, E1, E2)).


# John wanted to get the treasure, but it was guarded by a dragon.

want(_, E1, C2), get(C2, E1, E2), treasure(E2) -> plan(take(_, E1, E2)) => goal(E1, have(_, E1, E2)).
plan(protect(_, E1, E2)) => goal(E1, keep(_, E1, E2, E3)).
guard(_, E1, E2) => plan(protect(_, E1, E2)).

# John walked over to the treasure quietly.

# an opponent can only act on what they know
goal(E1, not(know(_, E2, location(E1)))) => opponent(E1, E2, E3).
# who hears someone, knows where they are
goal(E1, not(hear(_, E2, E1))) => goal(E1, not(know(_, E2, location(E1)))).
plan(keep_quiet(_, E1)) => goal(E1, not(hear(_, E2, E1))).
quiet(_, E1) => plan(keep_quiet(_, E1)).


# goal subsumption: a lasting state provides for a recurring goal

goal(E1, have(C1, E1, E2)), provides(have(C1, E1, E2), G1) => goal(E1, whenever(G1)).
# who loses what provided for a goal, needs something else for it
goal(E1, whenever(G1)), provided(E1, G1, E2) => end(_, E2).

# John loved drinking hot coffee. He bought a thermos.

goal(E1, whenever(drink(_, E1, E2))) => love(_, E1, C3), drink(C3, E1, E2).

# Mary had to get a job.

get(C1, E1, E2), must(C1), job(E2) -> plan(obtain(_, E1, E2)) => goal(E1, have(_, E1, E2)).
