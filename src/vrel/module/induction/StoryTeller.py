from vrel.core.Solver import Solver
from vrel.entity.Atom import Atom
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Id import Id
from vrel.module.induction.ConflictNode import ConflictNode
from vrel.module.induction.EventNode import EventNode
from vrel.module.induction.ExplanationNode import ExplanationNode
from vrel.module.induction.GoalNode import GoalNode
from vrel.module.induction.PlanAnalyzer import PlanAnalyzer
from vrel.module.induction.PlanNode import FAILED, PlanNode
from vrel.module.induction.populate import populate

# relations between a step and the one before it
NONE = "none"
# an action for the goal that was just told
PURPOSE = "purpose"
# an action to overcome an obstacle
SOLUTION = "solution"
# something that stands in the way of the narrator's goal
OBSTACLE = "obstacle"
# someone else's action that fulfills the narrator's goal
RESULT = "result"
# the narrator's next action
CONTINUATION = "continuation"
# someone else's action, after an action of the narrator
SUCCESSION = "succession"


class StoryTeller:
    """
    Tells the story as one of the persons in it: only what this person knows, in the order of the story.
    The technique is described in docs/techniques/telling-a-story.md
    """

    analyzer: PlanAnalyzer
    narrator: Id
    context: ExecutionContext
    # step(Relation, Content)
    steps: list[Atom]
    # the goals that have been told
    told_goals: list[GoalNode]
    # was the last step an action of the narrator?
    is_own_turn: bool

    def __init__(self, analyzer: PlanAnalyzer, narrator: Id, context: ExecutionContext):
        self.analyzer = analyzer
        self.narrator = narrator
        self.context = context
        self.steps = []
        self.told_goals = []
        self.is_own_turn = False

    def tell(self) -> list[Atom]:
        # the known facts are in the order of the story
        for fact in self.analyzer.known_facts:
            node = self.analyzer.find_node(fact)
            # an action is told as the plan that it carries out
            if isinstance(node, EventNode) and isinstance(node.parent, PlanNode):
                if self.is_own(node.parent):
                    self.tell_own_action(node.parent)
                elif self.is_known(node.parent):
                    self.tell_other_action(node.parent)
        return self.steps

    def tell_own_action(self, plan: PlanNode):
        if self.tell_goal(self.find_highest_goal(plan)):
            relation = SOLUTION if self.tell_ignorance(plan) else PURPOSE
        elif self.is_own_turn:
            relation = CONTINUATION
        elif self.analyzer.find_replaced_plan(plan) is not None:
            relation = SOLUTION
        else:
            relation = NONE

        self.add_step(relation, plan.get_content()[0])
        self.is_own_turn = True

    # the narrator doesn't know why someone else does something, only what it means for the narrator's own goals
    def tell_other_action(self, plan: PlanNode):
        relation = SUCCESSION if self.is_own_turn else NONE

        for node in self.analyzer.nodes:
            if node.outcome_plan is plan and self.is_own(node):
                self.tell_goal(self.find_highest_goal(node))
                relation = OBSTACLE if node.outcome == FAILED else RESULT

        self.add_step(relation, plan.get_content()[0])
        self.is_own_turn = False

    # a goal is told when it first matters
    def tell_goal(self, goal: GoalNode) -> bool:
        if goal in self.told_goals:
            return False
        self.told_goals.append(goal)

        # this goal is there because the narrator has another goal, that is hard to reach
        if isinstance(goal.cause, ConflictNode):
            for own_goal in [goal.cause.goal1, goal.cause.goal2]:
                if self.is_own(own_goal):
                    self.tell_goal(self.find_highest_goal(own_goal))

        self.add_step(NONE, goal.atom)
        return True

    # who wants to know something, doesn't know it yet
    def tell_ignorance(self, node: ExplanationNode) -> bool:
        while node is not None:
            if isinstance(node, GoalNode) and node.get_content()[0].predicate == "know":
                self.add_step(OBSTACLE, Atom("not", node.get_content()))
                return True
            node = node.parent
        return False

    def add_step(self, relation: str, content: Atom):
        self.steps.append(Atom("step", relation, [content]))

    # the steps in between are obvious
    def find_highest_goal(self, node: ExplanationNode) -> GoalNode | None:
        highest = None
        while node is not None:
            if isinstance(node, GoalNode):
                highest = node
            node = node.parent
        return highest

    # a plan belongs to the person whose goal it serves
    def is_own(self, node: ExplanationNode) -> bool:
        goal = self.find_highest_goal(node)
        return goal is not None and self.is_narrator(goal.atom.arguments[0])

    # people know what they take part in, and what they witness: witness(Person, Plan)
    def is_known(self, plan: PlanNode) -> bool:
        for argument in plan.get_content()[0].arguments:
            if self.is_narrator(argument):
                return True

        if not self.analyzer.has_relation("witness"):
            return False

        populate(self.analyzer.event_memory, self.analyzer.dialog)
        solver = Solver(self.analyzer.induction_model)
        return len(solver.solve([Atom("witness", self.narrator, plan.get_content())])) > 0

    def is_narrator(self, value: any) -> bool:
        return isinstance(value, Id) and self.context.model.get_same_as_handler().same_as(self.narrator, value)
