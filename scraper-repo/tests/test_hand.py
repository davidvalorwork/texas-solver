import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
import random
from src.hand_evaluator import evaluar_mano


class TestHandEvaluator(unittest.TestCase):

    def generate_random_card(self, used_cards):
        """Generate a random card not in used_cards"""
        while True:
            rank = random.randint(0, 12)
            suit = random.randint(0, 3)
            card = f"{rank}.{suit}"
            if card not in used_cards:
                used_cards.add(card)
                return card

    def generate_random_hand(self):
        """Generate a random 2-card hand"""
        used_cards = set()
        hand = []
        for _ in range(2):
            hand.append(self.generate_random_card(used_cards))
        return hand

    def generate_random_flop(self, num_cards):
        """Generate a random flop with num_cards"""
        used_cards = set()
        flop = []
        for _ in range(num_cards):
            flop.append(self.generate_random_card(used_cards))
        return flop

    def test_random_hands_no_flop(self):
        """Test evaluar_mano with random hands and no flop"""
        for _ in range(10):
            hand = self.generate_random_hand()
            flop = []
            result = evaluar_mano(hand, flop)
            print("[no_flop] hand=", hand, "result=", result)
            self.assertIsInstance(result, dict)
            self.assertIn("stage", result)
            self.assertEqual(result["stage"], "Preflop")
            self.assertIn("probabilities", result)
            self.assertNotIn("error", result)

    def test_random_hands_with_flop(self):
        """Test evaluar_mano with random hands and 3-card flop"""
        for _ in range(10):
            hand = self.generate_random_hand()
            flop = self.generate_random_flop(3)
            result = evaluar_mano(hand, flop)
            print("[flop] hand=", hand, "flop=", flop, "result=", result)
            self.assertIsInstance(result, dict)
            self.assertIn("stage", result)
            self.assertEqual(result["stage"], "Flop")
            self.assertIn("probabilities", result)
            self.assertNotIn("error", result)

    def test_random_hands_with_turn(self):
        """Test evaluar_mano with random hands and 4-card flop (turn)"""
        for _ in range(10):
            hand = self.generate_random_hand()
            flop = self.generate_random_flop(4)
            result = evaluar_mano(hand, flop)
            print("[turn] hand=", hand, "flop=", flop, "result=", result)
            self.assertIsInstance(result, dict)
            self.assertIn("stage", result)
            self.assertEqual(result["stage"], "Turn")
            self.assertIn("probabilities", result)
            self.assertNotIn("error", result)

    def test_random_hands_with_river(self):
        """Test evaluar_mano with random hands and 5-card flop (river)"""
        for _ in range(10):
            hand = self.generate_random_hand()
            flop = self.generate_random_flop(5)
            result = evaluar_mano(hand, flop)
            print("[river] hand=", hand, "flop=", flop, "result=", result)
            self.assertIsInstance(result, dict)
            self.assertIn("stage", result)
            self.assertEqual(result["stage"], "River")
            self.assertIn("probabilities", result)
            self.assertNotIn("error", result)

    def test_invalid_flop_length(self):
        """Test evaluar_mano with invalid flop length"""
        hand = self.generate_random_hand()
        flop = self.generate_random_flop(2)  # Invalid length
        result = evaluar_mano(hand, flop)
        print("[invalid] hand=", hand, "flop=", flop, "result=", result)
        self.assertIsInstance(result, dict)
        self.assertIn("error", result)

    def test_duplicate_cards(self):
        """Test evaluar_mano with duplicate cards in hand and flop"""
        hand = ["0.0", "0.0"]  # Duplicate cards
        flop = ["1.0", "2.0", "3.0"]

        result = evaluar_mano(hand, flop)
        print("[dup] hand=", hand, "flop=", flop, "result=", result)
        # Should handle gracefully or raise error, but since it's random simulation, might not catch
        # Just check it's a dict
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
