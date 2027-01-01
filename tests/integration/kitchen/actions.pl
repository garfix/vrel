# to perform an action is to perform its steps

perform(Action) :- step(Action, Step), perform(Step).

# and to change the world: some states end, and others start

perform(Action) :- ends(Action, State), remove(State).
perform(Action) :- starts(Action, State), store(State).

# the steps, and the steps of these steps

part(Action, Step) :- step(Action, Step).
part(Action, Part) :- step(Action, Step), part(Step, Part).


# what the actions in a kitchen do

ends(put(_, E1, _), at(E1, E2)) :- at(E1, E2).
starts(put(_, E1, E2), at(E1, E2)).
starts(mix(_, _, Tool), dirty(Tool)).
starts(cut(_, _, Tool), dirty(Tool)).

# recipes

step(make(E1, 'cookies'), put(E1, 'bowl', 'counter')).
step(make(E1, 'cookies'), mix(E1, 'dough', 'spoon')).
step(make(E1, 'cookies'), put(E1, 'knife', 'counter')).
step(make(E1, 'cookies'), cut(E1, 'dough', 'knife')).
step(make(E1, 'cookies'), put(E1, 'bowl', 'sink')).

utensil('bowl').
utensil('spoon').
utensil('knife').
utensil('fork').
