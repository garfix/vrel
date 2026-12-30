import unittest

from vrel.core.DialogTester import DialogTester
from .create_system import create_system


class TestPAM(unittest.TestCase):
    """
    A basic application that creates a test and shows how to interact with the system.
    """

    def test_pam(self):

        # test the system
        tests = [
            [
                # Example from MicroPAM
                ["Willa was hungry. She picked up the Michelin guide. She got into her car.", "OK"],
                [
                    "Why did Willa pick up a Michelin guide?",
                    # original: Because she wanted to know the distance to a restaurant.
                    # CHANGED: the same answer as in PAM, see below
                    "Because she wanted to know where a restaurant was.",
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
                # original: Because John didn't want to get caught.
                ["Why did John leave?", "Because he didn't want to get caught."],
                [
                    "What were the consequences of John getting a gun?",
                    # original: John had a weapon which enabled him to rob the liquor store.
                    # CHANGED: a gun enables the plan to threaten someone; robbing the store is the goal of that plan
                    # this is the same type of answer as "This enabled him to ask him where he was"
                    "He had a weapon which enabled him to threaten the shopkeeper.",
                ],
                [
                    "What were the consequences of John threatening the shopkeeper?",
                    # original: The shopkeeper didn't want to get hurt so he gave John the money.
                    # the gender of the shopkeeper is not known
                    "The shopkeeper didn't want to get hurt so the shopkeeper gave him the money.",
                ],
                # original: John had some money.
                ["What were the consequences of the shopkeeper giving John the money?", "He had some money."],
                # original: John walked to the liquor store.
                ["How did John go to the liquor store?", "He walked to the liquor store."],
                # original: John got a gun and he walked to the liquor store.
                # CHANGED: a pronoun for John, because the question just mentioned him
                ["How did John threaten the shopkeeper?", "He got a gun and he walked to the liquor store."],
                # original: John walked.
                # CHANGED: a pronoun for John, because the question just mentioned him
                ["How did John leave?", "He walked."],
                [
                    "Tell the story from John's point of view.",
                    # original: I needed to get some dough. So I got myself this gun, and I walked down to the liquor store. I told the shopkeeper that if he didn't let me have the money then I would shoot him. So he handed it over. Then I left.
                    # CHANGED: the same content, in our own words
                    "I needed to get some money, so I got a gun, and I walked to the liquor store, and I threatened the shopkeeper. So the shopkeeper gave me the money. I didn't want to get caught, so I left.",
                ],
                [
                    "Tell the story from the owner's point of view.",
                    # original: I was minding the store when a man entered. He threatened me with a gun and demanded all the cash receipts. Well. I didn't want to get hurt, so I gave him the money. Then he escaped.
                    # CHANGED: the same content, in our own words
                    "A man walked to the liquor store. He threatened me. I didn't want to get hurt, so I gave him the money. Then he left.",
                ],
            ],
            [
                # Inference (2.2 Sample story)
                [
                    # original: Bill he would give him five dollars for it (a typo)
                    "John wanted Bill's bicycle. He walked over to Bill and asked him if he would give it to him. Bill refused. John told Bill he would give him five dollars for it, but Bill would not agree. John told Bill he would break his arm if he didn't let him have it. Bill let John have the bicycle.",
                    "OK",
                ],
                ["Why did John walk over to Bill?", "Because he wanted to get his bicycle."],
                ["Why did Bill give his bicycle to John?", "Because he didn't want to get hurt."],
                [
                    "What were the consequences of John's walking over to Bill?",
                    "This enabled him to ask him to give him Bill's bicycle.",
                ],
                [
                    "What were the consequences of John's asking Bill to give him Bill's bicycle?",
                    # original: Bill told him that Bill wouldn't give him Bill's bicycle.
                    # CHANGED: this is the same type of answer as "The shopkeeper didn't want to get hurt so ..."
                    "Bill wanted to keep his bicycle so he refused.",
                ],
                [
                    "Tell the story from John's point of view.",
                    # original: I wanted to get Bill's bicycle. So I walked over to him, and I asked him to hand it over. He told me that he wouldn't hand it over. So I asked him to sell it to me for five dollars. Then he told me that he wouldn't hand over his bicycle. I told him that if he didn't hand it over then I would break his arm. He handed over his bicycle.
                    # CHANGED: the same content, in our own words
                    "I wanted to get Bill's bicycle, so I walked over to Bill, and I asked him to give me his bicycle, but he refused. So I offered him five dollars for it, but he refused. So I threatened to break his arm. So he gave me his bicycle.",
                ],
                [
                    "Tell the story from Bill's point of view.",
                    # original: John came over. He asked me to give him my bicycle. I wanted to keep the bicycle, so I told him that I wouldn't give it to him. Then he offered to buy it for five bucks. I wanted to keep the bicycle, so I told him that I wouldn't give it to him. He told me that if I didn't give it to him then he would break my arm. I didn't want to get hurt. So I gave him my bicycle.
                    # CHANGED: the same content, in our own words
                    "John walked over to me. He asked me to give him my bicycle. I wanted to keep my bicycle, so I refused. Then he offered me five dollars for it. I wanted to keep my bicycle, so I refused. Then he threatened to break my arm. I didn't want to get hurt, so I gave him my bicycle.",
                ],
            ],
            [
                # Inference (1.1 Introduction; 1.4 Goals)
                [
                    "One day, John went through a red light and was pulled over by a cop. John had just gotten a summons for speeding the previous week, and was told that if he got another violation, his license would be taken away. Then John remembered that he had two tickets for the Giants' game on him. He told the cop that he would give them to him if he would forget the whole incident. The cop happened to be a terrific football fan. He took John's tickets and drove away.",
                    "OK",
                ],
                [
                    "Why did John offer the cop a couple of tickets?",
                    "Because he was afraid he was going to lose his license if he got another summons.",
                ],
            ],
            [
                # Goal subsumption (5.2 Goal subsumption state establishment)
                ["John loved drinking hot coffee. He bought a thermos.", "OK"],
                ["Why did John buy a thermos?", "So he could enjoy drinking hot coffee whenever he wanted to."],
            ],
            [
                # Goal subsumption (1.2 PAM (3); 5.4 Goal subsumption state termination)
                [
                    "John and Mary were married. Then one day, John was killed in a car accident. Mary had to get a job.",
                    "OK",
                ],
                ["Why did Mary need employment?", "John died and so she needed a source of money."],
            ],
            [
                # Goal conflict resolution (7.3.1.1 Factors involved in time-based goal conflicts)
                [
                    "John had just enough money to buy either a stereo or a television, but he only had enough money for one. John bought a stereo and stole a television set.",
                    "OK",
                ],
                [
                    "Why did John decide to steal the television set?",
                    # original: Because John no longer had enough money left to buy one.
                    # CHANGED: a pronoun for John, because the question just mentioned him
                    "Because he no longer had enough money left to buy one.",
                ],
            ],
            [
                # Goal conflict resolution (1.2 PAM (4); 1.6 What this thesis is about; 7.3.1.2 Computer example)
                [
                    "John wanted to watch the football game, but he had a paper due the next day. John watched the football game. John failed civics.",
                    "OK",
                ],
                [
                    "Why did John fail a course in Civics?",
                    # original: He failed to hand in an assignment.
                    # CHANGED: the same form as the other answers to "why"
                    "Because he failed to hand in an assignment.",
                ],
            ],
            [
                # Goal competition (8.1.1 Goal competition)
                [
                    "John told Mary he wanted to watch the football game. Mary said that she wanted to watch the Bolshoi ballet. Mary put on channel 3. John got out the lawnmower.",
                    "OK",
                ],
                [
                    "What would have happened if Mary hadn't wanted to watch the ballet?",
                    "John would have been able to watch the football game.",
                ],
            ],
            [
                # Anti-planning (9.3.2.1 Computer example)
                [
                    "John wanted to win the stockcar race. Bill also wanted to win the stockcar race. Before the race John cut Bill's ignition wire.",
                    "OK",
                ],
                ["Why did John break an ignition wire?", "Because he was trying to prevent Bill from racing."],
            ],
            [
                # Anti-planning  9.3.3.2.1 A Computer example
                [
                    "John wanted to get the treasure, but it was guarded by a dragon. John walked over to the treasure quietly.",
                    "OK",
                ],
                [
                    "Why did John sneak over to the treasure?",
                    "Because he was trying to get the treasure and he wanted to prevent the dragon from knowing where he was.",
                ],
            ],
            [
                # Objects (1.2 PAM (2) and 11.2.2 Computer example)
                ["Willa was hungry. She picked up the Michelin guide and got into her car.", "OK"],
                # original: "Willa" instead of "she" and "her", in all answers
                ["Why did Willa pick up the Michelin Guide?", "Because she wanted to know where a restaurant was."],
                ["Why did Willa get into her car?", "Because she wanted to get to a restaurant."],
                [
                    "What were the consequences of Willa picking up the Michelin Guide?",
                    "This enabled her to read the Michelin Guide.",
                ],
                [
                    "What were the consequences of Willa getting into her automobile?",
                    "This enabled her to drive somewhere.",
                ],
                # original: Willa walked to her automobile.
                ["How did Willa get into her car?", "She walked to her car."],
                [
                    "Tell the story from Willa's point of view.",
                    "I wanted to get something to eat, but I didn't know where a restaurant was. So I picked up the Michelin Guide, and I got into my car.",
                ],
            ],
        ]

        for session in tests:

            system = create_system()

            tester = DialogTester(self, session, system)
            tester.run()
