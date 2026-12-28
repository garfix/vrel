import unittest
import pathlib

from vrel.core.constants import E1
from vrel.core.Solver import Solver
from vrel.entity.Atom import Atom
from vrel.entity.SentenceRequest import SentenceRequest
from vrel.entity.Variable import Variable
from vrel.core.BasicGenerator import BasicGenerator
from vrel.core.BasicSystem import BasicSystem
from vrel.core.DialogTester import DialogTester
from vrel.grammar.en_us_write import get_en_us_write_grammar
from vrel.module.InductionModule import InductionModule
from vrel.module.PronounModule import PronounModule
from vrel.module.SameAsModule import SameAsModule
from vrel.module.induction.GoalNode import GoalNode
from vrel.processor.semantic_composer.SemanticComposer import SemanticComposer
from vrel.processor.semantic_executor.AtomExecutor import AtomExecutor
from vrel.core.Model import Model
from vrel.processor.parser.BasicParser import BasicParser
from vrel.module.DeductionModule import DeductionModule
from .PAMModule import PAMModule
from .read_grammar import get_read_grammar
from .write_grammar import get_write_grammar


class TestPAM(unittest.TestCase):
    """
    A basic application that creates a test and shows how to interact with the system.
    """

    def create_system(self):
        path = pathlib.Path(__file__).parent

        # define the database

        facts = PAMModule()

        # create a store for same_as relations

        same_as = SameAsModule()

        # pronoun handling

        pronouns = PronounModule()

        # define the intents and other inferences

        inferences = DeductionModule()
        inferences.import_rules(path / "intents.pl")
        inferences.import_rules(path / "deductions.pl")

        # add the plan analyzer

        event_memory = PAMModule()
        induction_model = Model([event_memory, inferences, same_as])

        inductions = InductionModule(induction_model, event_memory)
        inductions.import_plan_analyzer_rules(path / "plan_analysis.pl")

        # define the model

        model = Model([facts, inferences, inductions, same_as, pronouns])

        # define the system

        parser = BasicParser(sentence_categories=["decl", "question"])
        parser.add_grammar_rules(get_read_grammar())

        composer = SemanticComposer()
        executor = AtomExecutor()

        generator = BasicGenerator(model)
        generator.add_grammar_rules(get_en_us_write_grammar())
        generator.add_grammar_rules(get_write_grammar())

        system = BasicSystem(
            model=model,
            parser=parser,
            composer=composer,
            executor=executor,
            output_generator=generator,
        )

        return system

    def test_pam(self):

        # test the system
        tests = [
            [
                # Example from MicroPAM
                ["Willa was hungry. She picked up the Michelin guide. She got into her car.", "OK"],
                [
                    "Why did Willa pick up a Michelin guide?",
                    "Because she wanted to know the distance to a restaurant.",
                ],
            ],
            [
                # 14 A detailed example
                [
                    "John was lost. He pulled over to a farmer standing by the side of the road. He asked him where he was.",
                    "OK",
                ],
                ["Why did John pull over to a farmer?", "Because he wanted to know where he was."],
                ["Why did John ask a farmer to tell him where he was?", "Because he wanted to get someplace."],
                [
                    "What were the consequences of John's pulling over to a farmer?",
                    # original: This enabled him to ask him where John was.
                    # but I think this doesn't sound natural
                    "This enabled him to ask him where he was.",
                ],
                ["What happened when John pulled over to a farmer?", "He asked him to tell him where he was."],
                ["What happened when John asked a farmer to tell him where he was?", "I don't know."],
                ["How did John go over to a farmer?", "He drove over to him."],
            ],
            [
                # Inference (1.2 PAM; 1.7 A PAM Example)
                [
                    "John wanted money. He got a gun and walked into the liquor store. He told the owner he wanted some money. The owner gave John the money and John left.",
                    "OK",
                ],
                # original: Because John wanted to rob the liquor store.
                ["Why did John get a gun?", "Because he wanted to rob the liquor store."],
                # original: Because John needed to get some money.
                ["Why did John threaten the shopkeeper?", "Because he needed to get some money."],
                ["Why did the shopkeeper give John the money?", "Because the shopkeeper didn't want to get hurt."],
                ["Why did John leave?", "Because John didn't want to get caught."],
                [
                    "What were the consequences of John getting a gun?",
                    "John had a weapon which enabled him to rob the liquor store.",
                ],
                [
                    "What were the consequences of John threatening the shopkeeper?",
                    "The shopkeeper didn't want to get hurt so he gave John the money.",
                ],
                ["What were the consequences of the shopkeeper giving John the money?", "John had some money."],
                # original: John walked to the liquor store.
                ["How did John go to the liquor store?", "He walked to the liquor store."],
                ["How did John threaten the shopkeeper?", "John got a gun and he walked to the liquor store."],
                ["How did John leave?", "John walked."],
                [
                    "Story from John's point of view",
                    "I needed to get some dough. So I got myself this gun, and I walked down to the liquor store. I told the shopkeeper that if he didn't let me have the money then I would shoot him. So he handed it over. Then he left.",
                ],
                [
                    "Story from the owner's point of view",
                    "I was minding the store when a man entered . He threatened me with a gun and demanded all the cash receipts. W ell. I didn't want to get hurt, so I gave him the money. Then he escaped.",
                ],
            ],
            [
                # Inference (1.1 Introduction; 1.4 Goals)
                # ["One day, John went through a red light and was pulled over. John had just gotten a summons for speeding by a cop the previous week, and was told that if he got another violation, his license would be taken away. Then John remembered that he had two tickets for the Giants' game on him. He told the cop that he would give them to him if he would forget the whole incident. The cop happened to be a terrific football fan. He took John's tickets and drove away.", "OK"],
                # ["Why did John offer the cop a couple of tickets?", "Because he was afraid he was going to lose his license if he got another summons."],
            ],
            # [
            #     # Inference (2.2 Sample story)
            #     ["John wanted Bill's bicycle. He walked over to Bill and asked him if he would give it to him. Bill refused. Bill he would give him five dollars for it, but Bill would not agree. John told Bill he would break his arm if he didn't let him have it. Bill let John have the bicycle.", "OK"],
            #     ["Why did John walk over to Bill?", "Because he wanted to get his bicycle."],
            #     ["Why did Bill give his bicycle to John", "Because he didn't want to get hurt."],
            #     ["What were the consequences of John's walking over to Bill?", "This enabled him to ask him to give him Bill's bicycle."],
            #     ["What were the consequences of John's asking Bill to give him Bill's bicycle?", "Bill told him that Bill wouldn't give hiw Bill's bicycle."],
            #     ["Tell the story from John's point of view", "I wanted to get Bill's bicycle. So I walked over to him, and I asked him to hand it over. He told me that he wouldn't hand it over. So I asked him to sell It to me for five dollars. Then he told me that he wouldn't hand over his bicycle. I told him that If he didn't hand it over then I would break his arm. He handed over his bicycle."],
            #     ["Tell the story from Bill's point of view", "John came over. He asked me to give him my bicycle. I wanted to keep the bicycle, so I told him that I wouldn't give it to him. Then he offered to buy it for five bucks. I wanted to keep the bicycle , so I told him that I wouldn't give it to him . He told me that if I didn't give it to him then he would break my arm. I didn't want to get hurt. So I gave him my bicycle."],
            # ],
            # [
            #     # Goal subsumption (5.2 Goal subsumption state establishment)
            #     ["John loved drinking hot coffee. He bought a thermos.", "OK"],
            #     ["Why did John buy a thermos?", "So he could enjoy drinking hot coffee whenever he wanted to."],
            # ],
            # [
            #     # Goal subsumption (1.2 PAM (3); 5.3 Goal subsumption state replacement)
            #     ["John and Mary were married. Then one day, John was killed in a car accident. Mary had to get a job.", "OK"],
            #     ["Why did Mary need employment?", "John died and so she needed a source of money."],
            # ],
            # [
            #     # Goal conflict resolution (7.3.1.1 Factors involved in time-based goal conflicts)
            #     ["John had just enough money to buy either a stereo or a television, but he only had enough money for one. John bought a stereo and stole a television set.", "OK"],
            #     ["Why did John decide to steal the television set?", "Because John no longer had enough money left to buy one."],
            # ],
            # [
            #     # Goal conflict resolution (1.2 PAM (4); 1.6 What this thesis is about; 7.3.1.2 Computer example)
            #     ["John wanted to watch the football game, but he had a paper due the next day. John watched the football game. He failed civics.", "OK"],
            #     ["Why did John fail a course in Civics?", "He failed to hand in an assignment"],
            # ],
            # [
            #     # Goal competition (8.1.1 Goal competition)
            #     ["John told Mary he wanted to watch the football game. Mary said that she wanted to watch the Bolshoi ballet. Mary put on channel 3. John got out the lawnmower.", "OK"],
            #     ["What would have happened if Mary hadn't wanted to watch the ballet?", "John would have been able to watch the football game."],
            # ],
            # [
            #     # Anti-planning  9.3.2.1 A computer example
            #     ["John wanted to win the stockcar race. Bill also want to win the stockcar race. Before the race John cut Bill's ignition wire.", "OK"],
            #     ["Why did John break an ignition wire?", "Because he was trying to prevent Bill from racing."],
            # ],
            # [
            #     # Anti-planning  9.3.3.2.1 A Computer example
            #     ["John wanted to get the treasure, but it was guarded by a dragon. John walked over to the treasure quietly.", "OK"],
            #     ["Why did John sneak over to the treasure?", "Because he was trying to get the treasure and he wanted to prevent the dragon from knowing where he was."],
            # ],
            # [
            #     # Objects (1.2 PAM (2) and 11.2.2 Computer example)
            #     ["Willa was hungry. She picked up the Michelin guide and got into her car.", "OK"],
            #     ["Why did Willa pick up the Michelin Guide?" , "Because Willa wanted to know where a restaurant was."],
            #     ["Why did Willa get into her car?", "Because Willa wanted to get to a restaurant."],
            #     ["What were the consequences of Willa picking up the Michelin Guide?", "This enabled Willa to read the Michelin Guide."],
            #     ["What were the consequences of Willa getting into her automobile?", "This enabled Willa to drive somewhere."],
            #     ["How did Willa get into her car?", "Wila walked to her automobile."],
            #     ["The story from Willa's point of view", "I wanted to get something to eat, but I didn't know where a restaurant was. So I picked up the Michelin Guide and I got into my car."],
            # ],
        ]

        for session in tests:

            system = self.create_system()

            tester = DialogTester(self, session, system)
            tester.run()

    def test_definite_description(self):
        """
        "the farmer" is the farmer that was mentioned before, although the new one has already been stored
        """
        system = self.create_system()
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
        system = self.create_system()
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

        DialogTester(self, session, self.create_system()).run()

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

        DialogTester(self, session, self.create_system()).run()

    def test_threat_is_expected(self):
        """
        Telling someone that you want money is a threat, if a robbery is expected
        """
        session = [
            ["John wanted money. He got a gun. He told the owner he wanted some money.", "OK"],
            ["Why did John threaten the owner?", "Because he needed to get some money."],
        ]

        DialogTester(self, session, self.create_system()).run()

    def test_no_robbery_without_gun(self):
        """
        Without a gun, telling someone that you want money doesn't make it a robbery
        """
        system = self.create_system()
        system.enter(SentenceRequest("John wanted money. He told the owner he wanted some money."))
        self.assertEqual(system.get_output(), "OK")
        self.assertEqual(self.find_goals(system, "rob"), [])

    def test_goal_caused_by_other_actor(self):
        """
        The threat of John is the cause of the owner's goal, but the owner doesn't share John's purpose
        """
        story = "He told the owner he wanted some money. The owner gave John the money."

        system = self.create_system()
        system.enter(SentenceRequest("John wanted money. He got a gun. " + story))
        goals = self.find_goals(system, "not")
        self.assertEqual(len(goals), 1)
        self.assertIsNone(goals[0].parent)
        self.assertEqual(goals[0].cause.get_atom().arguments[0][0].predicate, "threaten")

        # no gun, no threat, no fear
        system = self.create_system()
        system.enter(SentenceRequest("John wanted money. " + story))
        self.assertEqual(self.find_goals(system, "not"), [])

    def test_predicted_event_is_linked(self):
        """
        Being in the store is part of the robbery that was expected
        """
        system = self.create_system()
        system.enter(SentenceRequest("John wanted money. He got a gun and walked into the liquor store."))

        robberies = self.find_goals(system, "rob")
        be_in = self.find_goals(system, "be_in")
        self.assertEqual(len(robberies), 1)
        self.assertEqual(len(be_in), 1)
        self.assertIs(be_in[0].parent, robberies[0])

    def find_goals(self, system, predicate: str) -> list:
        goals = []
        for module in system.model.modules:
            if isinstance(module, InductionModule):
                for node in module.plan_analyzer.nodes:
                    if isinstance(node, GoalNode) and node.get_atom().arguments[0][0].predicate == predicate:
                        goals.append(node)
        return goals
