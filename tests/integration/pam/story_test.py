import unittest

from vrel.core.constants import E1, E2, E3
from vrel.core.DialogTester import DialogTester
from vrel.core.Solver import Solver
from vrel.entity.Atom import Atom
from vrel.entity.Id import Id
from vrel.entity.SentenceRequest import SentenceRequest
from vrel.entity.Variable import Variable
from vrel.module.InductionModule import InductionModule
from vrel.module.induction.GoalNode import FULFILLED, GoalNode
from vrel.module.induction.PlanAnalyzer import PlanAnalyzer
from vrel.module.induction.PlanNode import FAILED, PlanNode
from vrel.module.induction.find_event import find_event
from .create_system import create_system


class TestStory(unittest.TestCase):
    """
    Tests a single aspect of understanding a story: references, events, goals and causes
    """

    def test_definite_description(self):
        """
        "the farmer" is the farmer that was mentioned before, although the new one has already been stored
        """
        system = create_system()
        story = "John was lost. He pulled over to a farmer standing by the side of the road. The farmer was hungry."
        system.enter(SentenceRequest(story))

        farmers = Solver(system.model).solve([Atom("farmer", E1)])
        first_ids = system.model.get_same_as_handler().get_same_as(farmers[0]["E1"])
        self.assertEqual(len(farmers), 2)
        self.assertIn(farmers[1]["E1"], first_ids)

    def test_references_in_robbery(self):
        """
        The owner gives the money that John asked for, to John
        """
        system = create_system()
        story = (
            "John wanted money. He got a gun and walked into the liquor store. He told the owner he wanted some money. "
            + "The owner gave John the money and John left."
        )
        system.enter(SentenceRequest(story))
        self.assertEqual(system.get_output(), "OK")

        event1, event2, event3 = Variable("Event1"), Variable("Event2"), Variable("Event3")
        john, owner, money = Variable("John"), Variable("Owner"), Variable("Money")
        results = Solver(system.model).solve(
            [
                Atom("tell", event1, john, owner, event2),
                Atom("want", event2, john, money),
                Atom("give", event3, owner, money, john),
            ]
        )
        self.assertGreater(len(results), 0)

    def test_events_in_one_sentence(self):
        """
        "He got a gun and walked into the liquor store": both events are part of the same robbery
        """
        session = [
            ["John wanted money. He got a gun and walked into the liquor store.", "OK"],
            ["Why did John get a gun?", "Because he wanted to rob the liquor store."],
            ["How did John go to the liquor store?", "He walked to the liquor store."],
        ]

        DialogTester(self, session, create_system()).run()

    def test_goal_determines_reading(self):
        """
        Who gives the bicycle to whom, depends on what John wants
        """
        john, bill = Id("John", "person"), Id("Bill", "person")

        for start, giver, receiver in [
            ("John wanted Bill's bicycle.", bill, john),
            # nothing explains the question, so the most salient reading is used
            ("John was hungry.", john, bill),
        ]:
            system = create_system()
            system.enter(SentenceRequest(start + " He walked over to Bill and asked him if he would give it to him."))
            self.assertEqual(system.get_output(), "OK")

            solver = Solver(system.model)
            self.assertEqual(len(solver.solve([Atom("give", E1, giver, E2, receiver)])), 1, start)
            self.assertEqual(len(solver.solve([Atom("give", E1, receiver, E2, giver)])), 0, start)

    def test_possessive_pronoun(self):
        """
        "His bicycle" is the bicycle of the one who is known to have a bicycle
        """
        story = "John wanted Bill's bicycle. John asked Bill if he would give it to him."
        session = [
            [story, "OK"],
            # John is more salient than Bill
            ["Why did John ask Bill to give him his bicycle?", "Because he wanted to get his bicycle."],
        ]
        DialogTester(self, session, create_system()).run()

        # if both have a bicycle, "his" would be John's
        session = [
            ["Bill wanted John's bicycle. " + story, "OK"],
            ["Why did John ask Bill to give him Bill's bicycle?", "Because he wanted to get Bill's bicycle."],
        ]
        DialogTester(self, session, create_system()).run()

    def test_embedded_event_has_not_happened(self):
        """
        "He asked if he would give it" is not an event of giving
        """
        story = (
            "John wanted Bill's bicycle. John told Bill he would break his arm if he didn't let him have it. "
            + "John asked Bill if he would give it to him."
        )
        session = [
            [story, "OK"],
            ["Why did Bill give his bicycle to John?", "I don't know."],
        ]
        system = create_system()
        DialogTester(self, session, system).run()
        self.assertEqual(self.find_goals(system, "not"), [])

    red_light = "One day, John went through a red light and was pulled over by a cop."
    warning = "John had just gotten a summons for speeding the previous week, and was told that if he got another violation, his license would be taken away."
    tickets = "Then John remembered that he had two tickets for the Giants' game on him."
    offer = "He told the cop that he would give them to him if he would forget the whole incident."

    def test_offence_is_cause(self):
        """
        The cop pulls John over because of the red light; someone who isn't a cop has no reason to do so
        """
        system = create_system()
        system.enter(SentenceRequest(self.red_light))
        goals = self.find_goals(system, "fine")
        self.assertEqual(len(goals), 1)
        self.assertEqual(goals[0].cause.atom.predicate, "go_through")

        system = create_system()
        system.enter(SentenceRequest("One day, John went through a red light and was pulled over by a farmer."))
        self.assertEqual(system.get_output(), "OK")
        self.assertEqual(self.find_goals(system, "fine"), [])

    def test_offer_prevents_loss(self):
        """
        John makes the offer to avoid a fine, and he wants to avoid the fine because of the warning
        """
        system = create_system()
        system.enter(SentenceRequest(" ".join([self.red_light, self.warning, self.tickets, self.offer])))

        lose, fine = [self.find_goal_about(system, predicate) for predicate in ["lose", "fine"]]
        self.assertIs(fine.parent, lose)
        self.assertEqual(lose.cause.atom.predicate, "tell")

        # "he would give them to him if he would forget": John gives, the cop forgets
        solver = Solver(system.model)
        john = Id("John", "person")
        same_as = system.model.get_same_as_handler()
        cop = solver.solve([Atom("cop", E1)])[0]["E1"]
        give = solver.solve([Atom("give", E1, john, E2, E3)])
        self.assertEqual(len(give), 1)
        self.assertTrue(same_as.same_as(give[0]["E3"], cop))
        ticket = solver.solve([Atom("tickets", E1)])[0]["E1"]
        self.assertTrue(same_as.same_as(give[0]["E2"], ticket))
        forget = solver.solve([Atom("forget", E1, E2, E3)])
        self.assertTrue(same_as.same_as(forget[0]["E2"], cop))

    def test_no_warning_no_goal(self):
        """
        Without the warning, the story doesn't tell why John makes the offer
        """
        session = [
            [" ".join([self.red_light, self.tickets, self.offer]), "OK"],
            ["Why did John offer the cop a couple of tickets?", "I don't know."],
        ]
        DialogTester(self, session, create_system()).run()

    def test_warning_about_something_else(self):
        """
        A warning is only a reason to avoid a fine if it is about a violation
        """
        warning = self.warning.replace("another violation", "another bicycle")
        session = [
            [" ".join([self.red_light, warning, self.tickets, self.offer]), "OK"],
            ["Why did John offer the cop a couple of tickets?", "I don't know."],
        ]
        DialogTester(self, session, create_system()).run()

    def test_condition(self):
        """
        Only a restaurant guide tells where a restaurant is
        """
        session = [
            ["Willa was hungry. She picked up a summons.", "OK"],
            ["Why did Willa pick up a summons?", "I don't know."],
        ]
        DialogTester(self, session, create_system()).run()

    def test_condition_told_earlier(self):
        """
        That the man is a cop, was told in an earlier sentence
        """
        system = create_system()
        system.enter(
            SentenceRequest("John walked over to a cop. John went through a red light and was pulled over by him.")
        )
        self.assertEqual(system.get_output(), "OK")
        self.assertEqual(len(self.find_goals(system, "fine")), 1)

    def test_accepted_offer(self):
        """
        When the cop accepts the tickets, his plan to fine John fails
        """
        system = create_system()
        system.enter(SentenceRequest(" ".join([self.red_light, self.warning, self.tickets, self.offer])))
        fine = self.find_goals(system, "fine")[0]
        plans = self.find_plans(system, "stop")
        self.assertEqual(len(plans), 1)
        self.assertIs(plans[0].parent, fine)
        self.assertIsNone(plans[0].outcome)

        system.enter(SentenceRequest("He took John's tickets and drove away."))
        self.assertEqual(plans[0].outcome, FAILED)
        self.assertEqual(self.find_goals(system, "receive")[0].outcome, FULFILLED)

        # "John's tickets" are the ones that he offered
        solver = Solver(system.model)
        tickets = solver.solve([Atom("tickets", E1)])
        for other in tickets:
            self.assertTrue(system.model.get_same_as_handler().same_as(tickets[0]["E1"], other["E1"]))

    def find_goal_about(self, system, predicate: str) -> GoalNode:
        """
        Finds the goal to prevent `predicate`
        """
        for goal in self.find_goals(system, "not"):
            if goal.get_content()[0].arguments[0][0].predicate == predicate:
                return goal
        self.fail(f"There is no goal to prevent {predicate}")

    def find_plans(self, system, predicate: str) -> list[PlanNode]:
        plans = []
        for node in self.find_analyzer(system).nodes:
            if isinstance(node, PlanNode) and node.atom is not None:
                if node.get_content()[0].predicate == predicate:
                    plans.append(node)
        return plans

    def test_question_mentions_story_entity(self):
        """
        "a farmer" in a question is the farmer from the story, so it keeps him salient enough for "him"
        """
        why_ask = ["Why did John ask a farmer to tell him where he was?", "Because he wanted to get someplace."]
        session = [
            [
                "John was lost. He pulled over to a farmer standing by the side of the road. He asked him where he was.",
                "OK",
            ],
            why_ask,
            why_ask,
            why_ask,
            why_ask,
            ["What happened when John pulled over to a farmer?", "He asked him to tell him where he was."],
        ]

        DialogTester(self, session, create_system()).run()

    def test_threat_is_expected(self):
        """
        Telling someone that you want money is a threat, if a robbery is expected
        """
        session = [
            ["John wanted money. He got a gun. He told the owner he wanted some money.", "OK"],
            ["Why did John threaten the owner?", "Because he needed to get some money."],
        ]

        DialogTester(self, session, create_system()).run()

    def test_no_robbery_without_gun(self):
        """
        Without a gun, telling someone that you want money doesn't make it a robbery
        """
        system = create_system()
        system.enter(SentenceRequest("John wanted money. He told the owner he wanted some money."))
        self.assertEqual(system.get_output(), "OK")
        self.assertEqual(self.find_goals(system, "rob"), [])

    def test_goal_caused_by_other_actor(self):
        """
        The threat of John is the cause of the owner's goal, but the owner doesn't share John's purpose
        """
        story = "He told the owner he wanted some money. The owner gave John the money."

        system = create_system()
        system.enter(SentenceRequest("John wanted money. He got a gun. " + story))
        goals = self.find_goals(system, "not")
        self.assertEqual(len(goals), 1)
        self.assertIsNone(goals[0].parent)
        self.assertEqual(goals[0].cause.atom.arguments[0][0].predicate, "threaten")

        # no gun, no threat, no fear
        system = create_system()
        system.enter(SentenceRequest("John wanted money. " + story))
        self.assertEqual(self.find_goals(system, "not"), [])

    def test_escape(self):
        """
        John's own threat is the cause of his escape, even if the owner doesn't give him the money
        """
        start = "John wanted money. He got a gun and walked into the liquor store. "

        session = [
            [start + "He told the owner he wanted some money. John left.", "OK"],
            ["Why did John leave?", "Because he didn't want to get caught."],
        ]
        DialogTester(self, session, create_system()).run()

        # no threat, no reason to escape
        system = create_system()
        system.enter(SentenceRequest(start + "John left."))
        self.assertEqual(self.find_goals(system, "not"), [])

    def test_participants_stay_different(self):
        """
        John told the owner something, so John and the owner can't be the same person
        """
        start = "John wanted money. He got a gun. He told the owner he wanted some money. "

        for event in [
            # John doesn't comply with his own threat
            "John gave the owner the money.",
            # the owner doesn't need to escape
            "The owner left.",
        ]:
            system = create_system()
            system.enter(SentenceRequest(start + event))
            self.assertEqual(system.get_output(), "OK")
            self.assertEqual(self.find_goals(system, "not"), [])

            owners = Solver(system.model).solve([Atom("owner", E1)])
            self.assertGreater(len(owners), 0)
            for owner in owners:
                self.assertFalse(system.model.get_same_as_handler().same_as(owner["E1"], Id("John", "person")))

    def test_different_names(self):
        """
        People with different names are different people: the robbery isn't Bill's
        """
        system = create_system()
        session = [
            ["John wanted money. Bill got a gun and walked into the liquor store.", "OK"],
            ["Why did Bill get a gun?", "I don't know."],
        ]
        DialogTester(self, session, system).run()

        john, bill = Id("John", "person"), Id("Bill", "person")
        self.assertFalse(system.model.get_same_as_handler().same_as(john, bill))

    def test_failure(self):
        """
        Watching the game leaves no time for the paper, and this makes John fail the course
        """
        system = create_system()
        system.enter(
            SentenceRequest(
                "John wanted to watch the football game, but he had a paper due the next day. John watched the football game."
            )
        )
        passing, hand_in = self.find_goals(system, "pass")[0], self.find_goals(system, "hand_in")[0]
        write = self.find_plans(system, "write")
        self.assertEqual(len(write), 1)

        # a plan has failed, but the story doesn't tell that the goals have failed
        self.assertTrue(write[0].is_expected)
        self.assertEqual(write[0].outcome, FAILED)
        self.assertIsNone(hand_in.outcome)
        self.assertIsNone(passing.outcome)

        system.enter(SentenceRequest("John failed civics."))
        self.assertEqual(hand_in.outcome, FAILED)
        self.assertEqual(passing.outcome, FAILED)
        watch = self.find_plans(system, "watch")[0]
        for node in [write[0], hand_in, passing]:
            self.assertIs(node.outcome_plan, watch)
        self.assertEqual(self.find_goals(system, "see")[0].outcome, FULFILLED)

    def test_failure_needs_a_reason(self):
        """
        The story only explains why John failed if he couldn't write the paper
        """
        want = "John wanted to watch the football game."
        paper = "John wanted to watch the football game, but he had a paper due the next day."
        watch = " John watched the football game."
        write = " John wrote the paper."
        fail = " John failed civics."

        for story, name in [
            (paper + fail, "John"),
            (want + watch + fail, "John"),
            (paper + write + watch + fail, "John"),
            (paper + watch + write + fail, "John"),
            (paper + " Bill watched the football game." + fail, "John"),
            (paper + watch + " Bill failed civics.", "Bill"),
        ]:
            with self.subTest(story):
                session = [
                    [story, "OK"],
                    [f"Why did {name} fail a course in civics?", "I don't know."],
                ]
                DialogTester(self, session, create_system()).run()

    football_or_paper = "John wanted to watch the football game, but he had a paper due the next day."
    stereo_or_television = (
        "John had just enough money to buy either a stereo or a television, but he only had enough money for one."
    )

    def test_conflict(self):
        """
        Two goals conflict when there is not enough time or money for both, before anything has been done about it
        """
        for story, resource, goals in [
            (self.football_or_paper, "time", ["see", "hand_in"]),
            (self.stereo_or_television, "money", ["have", "have"]),
        ]:
            system = create_system()
            system.enter(SentenceRequest(story))
            conflicts = self.find_analyzer(system).get_conflicts()
            self.assertEqual(len(conflicts), 1)
            atom = conflicts[0].atom
            self.assertEqual(atom.arguments[2:], [resource, Id("John", "person")])
            self.assertEqual([goal[0].arguments[1][0].predicate for goal in atom.arguments[:2]], goals)

        for story in [
            "John wanted to watch the football game.",
            "John had a paper due the next day.",
            # there is no shortage
            "John wanted to watch the football game, but he had a paper.",
            # these are the goals of different people
            "John wanted to watch the football game. Bill had a paper due the next day.",
        ]:
            system = create_system()
            system.enter(SentenceRequest(story))
            self.assertEqual(system.get_output(), "OK")
            self.assertEqual(self.find_analyzer(system).get_conflicts(), [], story)

    def test_conflict_and_other_plan(self):
        """
        Goals are in conflict, but plans fail: who steals the television, can still buy the stereo
        """
        for event, outcome in [(" John bought a television.", FAILED), (" John stole a television.", None)]:
            system = create_system()
            system.enter(SentenceRequest(self.stereo_or_television + event))
            self.assertEqual(len(self.find_analyzer(system).get_conflicts()), 1)
            plans = [plan for plan in self.find_plans(system, "buy") if plan.get_content()[0].arguments[2] == "stereo"]
            self.assertEqual([plan.outcome for plan in plans], [outcome], event)

    def test_conflict_is_cause(self):
        """
        Someone can solve a conflict by getting more of what is short
        """
        extension = " John asked for an extension."
        job = " John decided to take a second job."

        for story, question, answer in [
            (
                self.football_or_paper + extension,
                "Why did John ask for an extension?",
                "Because he didn't have enough time to see a football game and hand in an assignment.",
            ),
            (
                self.stereo_or_television + job,
                "Why did John decide to take a second job?",
                "Because he didn't have enough money to get a stereo and get a television.",
            ),
            # no conflict
            ("John had a paper due the next day." + extension, "Why did John ask for an extension?", "I don't know."),
            (job.strip(), "Why did John decide to take a second job?", "I don't know."),
            # a second job doesn't give more time, and an extension doesn't give more money
            (self.football_or_paper + job, "Why did John decide to take a second job?", "I don't know."),
            (self.stereo_or_television + extension, "Why did John ask for an extension?", "I don't know."),
            # someone else's conflict
            (
                self.football_or_paper + " Bill asked for an extension.",
                "Why did Bill ask for an extension?",
                "I don't know.",
            ),
        ]:
            with self.subTest(story):
                DialogTester(self, [[story, "OK"], [question, answer]], create_system()).run()

    def test_competition(self):
        """
        Two people can't watch different programs on the same television
        """
        john = "John told Mary he wanted to watch the football game."

        for mary, count in [
            (" Mary said that she wanted to watch the Bolshoi ballet.", 1),
            # they can watch the same program together
            (" Mary said that she wanted to watch the football game.", 0),
        ]:
            system = create_system()
            system.enter(SentenceRequest(john + mary))
            self.assertEqual(system.get_output(), "OK")
            self.assertEqual(len(self.find_goals(system, "see")), 2)
            self.assertEqual(len(self.find_analyzer(system).get_conflicts()), count, mary)

    def test_what_if_not(self):
        """
        Without an event or goal, the plans that failed because of it could have succeeded
        """
        john = "John told Mary he wanted to watch the football game."
        ballet = " Mary said that she wanted to watch the Bolshoi ballet."
        game = " Mary said that she wanted to watch the football game."
        channel = " Mary put on channel 3."
        no_ballet = "What would have happened if Mary hadn't wanted to watch the ballet?"
        civics = self.football_or_paper + " John watched the football game. John failed civics."

        for story, question, answer in [
            (
                john + ballet + channel,
                "What would have happened if Mary hadn't put on channel 3?",
                "John would have been able to watch the football game.",
            ),
            (
                john + ballet + " John put on channel 3.",
                "What would have happened if John hadn't wanted to watch the football game?",
                "Mary would have been able to watch the ballet.",
            ),
            # thesis p. 110: John might have passed Civics
            (
                civics,
                "What would have happened if John hadn't watched the football game?",
                "He might have passed civics.",
            ),
            (
                civics,
                "What would have happened if John hadn't wanted to watch the football game?",
                "He might have passed civics.",
            ),
            # nothing has failed
            (john + ballet, no_ballet, "I don't know."),
            (
                john + game + channel,
                "What would have happened if Mary hadn't wanted to watch the football game?",
                "I don't know.",
            ),
            # this didn't make anything fail
            (
                john + ballet + channel,
                "What would have happened if John hadn't wanted to watch the football game?",
                "I don't know.",
            ),
        ]:
            with self.subTest(story + " " + question):
                DialogTester(self, [[story, "OK"], [question, answer]], create_system()).run()

    race = "John wanted to win the stockcar race. Bill also wanted to win the stockcar race."

    def test_prevent_plan(self):
        """
        That Bill doesn't race is John's goal, because only one of them can win
        """
        system = create_system()
        system.enter(SentenceRequest(self.race + " Before the race John cut Bill's ignition wire."))

        john, bill = Id("John", "person"), Id("Bill", "person")
        goals = self.find_goals(system, "not")
        self.assertEqual(len(goals), 1)
        self.assertEqual(goals[0].atom.arguments[0], john)
        self.assertEqual(goals[0].get_content()[0].arguments[0][0].arguments[1], bill)
        self.assertIs(goals[0].cause, self.find_analyzer(system).get_conflicts()[0])

        # it succeeds, because Bill's plan fails
        self.assertEqual(goals[0].outcome, FULFILLED)
        for plan in self.find_plans(system, "race"):
            is_bill = plan.get_content()[0].arguments[1] == bill
            self.assertEqual(plan.outcome, FAILED if is_bill else None)

    def test_opponents(self):
        """
        Only opponents have a reason to prevent each other's plans
        """
        only_john = "John wanted to win the stockcar race."

        for story, question, answer in [
            (
                self.race + " Bill cut John's ignition wire.",
                "Why did Bill break an ignition wire?",
                "Because he was trying to prevent John from racing.",
            ),
            (
                self.race + " John cut Bill's ignition wire.",
                "What would have happened if John hadn't cut Bill's ignition wire?",
                "Bill might have won the race.",
            ),
            (self.race + " Mary cut Bill's ignition wire.", "Why did Mary break an ignition wire?", "I don't know."),
            (self.race + " John cut Mary's ignition wire.", "Why did John break an ignition wire?", "I don't know."),
            (self.race + " John cut Bill's arm.", "Why did John cut Bill's arm?", "I don't know."),
            (only_john + " John cut Bill's ignition wire.", "Why did John break an ignition wire?", "I don't know."),
        ]:
            with self.subTest(story):
                DialogTester(self, [[story, "OK"], [question, answer]], create_system()).run()

    def test_choice(self):
        """
        "Why did he decide to" asks why this plan was chosen: another plan had failed. "Why did he" asks for the purpose
        """
        story = (
            "John wanted Bill's bicycle. He walked over to Bill and asked him if he would give it to him. Bill refused. "
            + "John told Bill he would break his arm if he didn't let him have it."
        )
        session = [
            [story, "OK"],
            ["Why did John threaten Bill?", "Because he wanted to get his bicycle."],
            ["Why did John decide to threaten Bill?", "Because Bill refused."],
            # there was no other plan
            ["Why did John decide to walk over to Bill?", "Because he wanted to get his bicycle."],
        ]
        DialogTester(self, session, create_system()).run()

    def test_choice_needs_a_failed_plan(self):
        """
        Stealing is only explained if John couldn't buy the same thing anymore
        """
        money = (
            "John had just enough money to buy either a stereo or a television, but he only had enough money for one."
        )
        no_money = "Because he no longer had enough money left to buy one."

        for story, name, thing, answer in [
            (money + " John bought a television and stole a stereo.", "John", "stereo", no_money),
            (money + " John stole a television.", "John", "television", "I don't know."),
            (money + " John stole a television. John bought a stereo.", "John", "television", "I don't know."),
            (money + " Bill bought a stereo. John stole a television.", "John", "television", "I don't know."),
            (money + " John bought a stereo. Bill stole a television.", "Bill", "television", "I don't know."),
            ("John bought a stereo and stole a television.", "John", "television", "I don't know."),
        ]:
            with self.subTest(story):
                session = [
                    [story, "OK"],
                    [f"Why did {name} decide to steal the {thing}?", answer],
                ]
                DialogTester(self, session, create_system()).run()

    def test_predicted_event_is_linked(self):
        """
        Being in the store is part of the plan that was expected for the robbery
        """
        system = create_system()
        system.enter(SentenceRequest("John wanted money. He got a gun and walked into the liquor store."))

        robberies = self.find_goals(system, "rob")
        be_in = self.find_goals(system, "be_in")
        self.assertEqual(len(robberies), 1)
        self.assertEqual(len(be_in), 1)
        self.assertIs(be_in[0].parent.parent, robberies[0])

    def test_plan_states(self):
        """
        A plan can be unknown, then expected, then recognized. It remains the same plan.
        """
        system = create_system()

        # being in the store is needed for some plan to rob it
        system.enter(SentenceRequest("John wanted money. He walked into the liquor store."))
        plan = self.find_goals(system, "be_in")[0].parent
        self.assertIsNone(plan.atom)
        self.assertTrue(plan.is_expected)

        # the gun shows which plan it is
        system.enter(SentenceRequest("He got a gun."))
        self.assertEqual(plan.atom.arguments[0][0].predicate, "threaten")
        self.assertTrue(plan.is_expected)

        # John carries it out
        system.enter(SentenceRequest("He told the owner he wanted some money."))
        self.assertEqual(plan.atom.arguments[0][0].predicate, "threaten")
        self.assertFalse(plan.is_expected)

    def test_expected_plan_has_not_happened(self):
        """
        The threat is expected, but it can't be found as an event until John makes it
        """
        system = create_system()
        analyzer = self.find_analyzer(system)
        question = [Atom("threaten", E1, E2, E3)]

        system.enter(SentenceRequest("John wanted money. He got a gun and walked into the liquor store."))
        event, _ = find_event(
            question, analyzer.nodes, analyzer.dialog, analyzer.fact_modules, system.model
        )
        self.assertIsNone(event)

        system.enter(SentenceRequest("He told the owner he wanted some money."))
        event, _ = find_event(
            question, analyzer.nodes, analyzer.dialog, analyzer.fact_modules, system.model
        )
        self.assertIsNotNone(event)

    def test_concepts_are_relations(self):
        """
        An application can ask for the goals, plans and conflicts that the analyzer found
        """
        system = create_system()
        system.enter(SentenceRequest("John wanted money. He got a gun."))
        solver = Solver(system.model)

        goals = solver.solve([Atom("goal", Id("John", "person"), E1)])
        self.assertEqual([goal["E1"][0].predicate for goal in goals], ["have", "rob", "have"])
        self.assertEqual(solver.solve([Atom("goal", Id("Bill", "person"), E1)]), [])
        # the threat is only expected
        plans = solver.solve([Atom("plan", E1)])
        self.assertEqual([plan["E1"][0].predicate for plan in plans], ["obtain"])

        system = create_system()
        system.enter(SentenceRequest(self.football_or_paper))
        conflicts = Solver(system.model).solve([Atom("conflict", E1, E2, "time", E3)])
        self.assertEqual([conflict["E3"] for conflict in conflicts], [Id("John", "person")])

    def test_outcome(self):
        """
        John's goals are fulfilled by his own plan, and by the plan of the owner
        """
        start = "John wanted money. He got a gun and walked into the liquor store. "

        system = create_system()
        system.enter(SentenceRequest(start + "He told the owner he wanted some money. The owner gave John the money."))
        have_gun, have_money = self.find_goals(system, "have")
        self.assertEqual(have_gun.outcome, FULFILLED)
        self.assertEqual(have_gun.outcome_plan.atom.arguments[0][0].predicate, "obtain")
        self.assertEqual(have_money.outcome, FULFILLED)
        self.assertEqual(have_money.outcome_plan.atom.arguments[0][0].predicate, "comply")

        # nothing is known about the outcome of the robbery itself, and of not getting hurt
        self.assertIsNone(self.find_goals(system, "rob")[0].outcome)
        self.assertIsNone(self.find_goals(system, "not")[0].outcome)

        # John doesn't have the money yet
        system = create_system()
        system.enter(SentenceRequest(start + "He told the owner he wanted some money."))
        have_gun, have_money = self.find_goals(system, "have")
        self.assertEqual(have_gun.outcome, FULFILLED)
        self.assertIsNone(have_money.outcome)

    def test_consequences_depend_on_story(self):
        """
        A plan can be enabled without being carried out, but a reaction is only a consequence if it has happened
        """
        start = "John wanted money. He got a gun and walked into the liquor store."

        # there is no threat yet, but the gun makes it possible
        session = [
            [start, "OK"],
            [
                "What were the consequences of John getting a gun?",
                "He had a weapon which enabled him to threaten someone.",
            ],
        ]
        DialogTester(self, session, create_system()).run()

        # the owner doesn't respond
        session = [
            [start + " He told the owner he wanted some money. John left.", "OK"],
            [
                "What were the consequences of John threatening the shopkeeper?",
                "He didn't want to get caught so he left.",
            ],
        ]
        DialogTester(self, session, create_system()).run()

    def test_preparation(self):
        """
        A plan is made possible by the goals that were fulfilled for it, in the order of the story
        """
        threat = " He told the owner he wanted some money."
        question = "How did John threaten the owner?"

        session = [
            ["John wanted money. He got a gun and walked into the liquor store." + threat, "OK"],
            [question, "He got a gun and he walked to the liquor store."],
        ]
        DialogTester(self, session, create_system()).run()

        # the plan is still unknown when John walks into the store
        system = create_system()
        session = [
            ["John wanted money. He walked into the liquor store. He got a gun." + threat, "OK"],
            [question, "He walked to the liquor store and he got a gun."],
        ]
        DialogTester(self, session, system).run()
        self.assertEqual(len(self.find_goals(system, "rob")), 1)

        session = [
            [
                "John was lost. He pulled over to a farmer standing by the side of the road. He asked him where he was.",
                "OK",
            ],
            ["How did John ask a farmer to tell him where he was?", "He drove over to him."],
        ]
        DialogTester(self, session, create_system()).run()

    def test_no_threat_without_gun(self):
        """
        Being in the store is not enough to make it a threat
        """
        session = [
            [
                "John wanted money. He walked into the liquor store. He told the owner he wanted some money.",
                "OK",
            ],
            ["Why did John threaten the owner?", "I don't know."],
        ]
        DialogTester(self, session, create_system()).run()

    def test_method(self):
        """
        A plan only tells how something was done, if the action can be deduced from the plan
        """
        story = (
            "John wanted money. He got a gun and walked into the liquor store. He told the owner he wanted some money. "
            + "The owner gave John the money and John left."
        )
        session = [
            [story, "OK"],
            # the default
            ["How did John leave?", "He walked."],
            ["How did John go to the liquor store?", "He walked to the liquor store."],
            # these plans tell why it was done
            ["How did John get a gun?", "I don't know."],
            ["How did the shopkeeper give John the money?", "I don't know."],
        ]
        DialogTester(self, session, create_system()).run()

    def test_unknown(self):
        """
        The story doesn't tell why the owner left, or what came of it
        """
        session = [
            [
                "John wanted money. He got a gun and walked into the liquor store. He told the owner he wanted some money. The owner left.",
                "OK",
            ],
            ["Why did the owner leave?", "I don't know."],
            ["What were the consequences of John threatening the owner?", "I don't know."],
            ["How did the owner leave?", "I don't know."],
        ]
        DialogTester(self, session, create_system()).run()

    def test_manner(self):
        """
        The manner of an event has its own explanation, and is only explained if the question mentions it
        """
        treasure = "Because he was trying to get the treasure."
        for story, question, answer in [
            (
                "John wanted to get the treasure, but it was guarded by a dragon. John walked over to the treasure quietly.",
                "Why did John walk over to the treasure?",
                treasure,
            ),
            # there is no one who may not know it
            (
                "John wanted to get the treasure. John walked over to the treasure quietly.",
                "Why did John sneak over to the treasure?",
                treasure,
            ),
            # he didn't sneak
            (
                "John wanted to get the treasure, but it was guarded by a dragon. John walked over to the treasure.",
                "Why did John sneak over to the treasure?",
                "I don't know.",
            ),
        ]:
            with self.subTest(story=story, question=question):
                DialogTester(self, [[story, "OK"], [question, answer]], create_system()).run()

    def test_goal_about_knowledge(self):
        """
        It is John's goal that the dragon doesn't know where he is, because the dragon is his opponent
        """
        system = create_system()
        system.enter(
            SentenceRequest(
                "John wanted to get the treasure, but it was guarded by a dragon. John walked over to the treasure quietly."
            )
        )
        goals = [goal for goal in self.find_goals(system, "not") if goal.cause is not None]
        self.assertEqual(len(goals), 1)
        self.assertEqual(goals[0].cause.atom.predicate, "conflict")

        know = goals[0].get_content()[0].arguments[0][0]
        self.assertEqual(know.predicate, "know")
        dragons = Solver(system.model).solve([Atom("dragon", E1)])
        self.assertEqual(len(dragons), 1)
        self.assertTrue(system.model.get_same_as_handler().same_as(know.arguments[1], dragons[0]["E1"]))

    def test_lasting_state(self):
        """
        Someone wants a subsumption state if it provides for a recurring goal
        """
        married = "John and Mary were married. "
        job = "Why did Mary need employment?"
        thermos = "Why did Mary buy a thermos?"
        for story, question, answer in [
            # a marriage provides for both
            (
                married + "Then one day, Mary was killed in a car accident. John had to get a job.",
                "Why did John need employment?",
                "Mary died and so he needed a source of money.",
            ),
            # the marriage has not ended
            (married + "Mary had to get a job.", job, "I don't know."),
            # they were not married
            ("One day, John was killed in a car accident. Mary had to get a job.", job, "I don't know."),
            # it doesn't provide what was lost
            (
                married + "Then one day, John was killed in a car accident. Mary bought a thermos.",
                thermos,
                "I don't know.",
            ),
            # it is not her goal
            ("John loved drinking hot coffee. Mary bought a thermos.", thermos, "I don't know."),
            # it doesn't provide for this goal
            ("John loved drinking hot coffee. He bought a stereo.", "Why did John buy a stereo?", "I don't know."),
        ]:
            with self.subTest(story=story, question=question):
                DialogTester(self, [[story, "OK"], [question, answer]], create_system()).run()

    def test_point_of_view(self):
        """
        A narrator only tells what they know, and only the goals that are their own
        """
        lost = "John was lost. He pulled over to a farmer standing by the side of the road. He asked him where he was."
        race = "John wanted to win the stockcar race. Bill also wanted to win the stockcar race. "
        race += "Before the race John cut Bill's ignition wire."
        dragon = "John wanted to get the treasure, but it was guarded by a dragon. "
        dragon += "John walked over to the treasure quietly."
        for story, narrator, answer in [
            # who wants to know something, doesn't know it yet
            (
                lost,
                "John",
                "I wanted to get someplace, but I didn't know where I was. So I drove over to the farmer, and I asked him where I was.",
            ),
            # the farmer doesn't know John's name
            (lost, "the farmer", "A man drove over to me. He asked me where he was."),
            # the goal that follows from a conflict comes after the goal that is in conflict
            (
                race,
                "John",
                "I wanted to win the race. I wanted to prevent Bill from racing, so I damaged his ignition wire.",
            ),
            # Bill does nothing, but his plan fails
            (race, "Bill", "I wanted to win the race, but John damaged my ignition wire."),
            # the dragon doesn't know that John was there
            (dragon, "the dragon", "I wanted to keep the treasure, so I guarded the treasure."),
            # Mary isn't in the story
            (lost, "Mary", "I don't know."),
        ]:
            with self.subTest(story=story, narrator=narrator):
                request = f"Tell the story from {narrator}'s point of view."
                DialogTester(self, [[story, "OK"], [request, answer]], create_system()).run()

    def find_goals(self, system, predicate: str) -> list:
        goals = []
        for node in self.find_analyzer(system).nodes:
            if isinstance(node, GoalNode) and node.get_content()[0].predicate == predicate:
                goals.append(node)
        return goals

    def find_analyzer(self, system) -> PlanAnalyzer:
        for module in system.model.modules:
            if isinstance(module, InductionModule):
                return module.plan_analyzer
