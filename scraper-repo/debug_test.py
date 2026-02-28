import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.hand_evaluator import evaluar_mano
from src.card_converter import convert_hand_to_treys
from treys import Card, Deck, Evaluator
from itertools import combinations

# Test with simple hand
hand = ['12.0', '11.2']  # Ace of clubs, King of hearts
flop = []

treys_hand = convert_hand_to_treys(hand)
board = []
print("Treys hand:", treys_hand)
print("Type of card:", type(treys_hand[0]))
print("Hash of card:", hash(treys_hand[0]))
print("Card == Card:", treys_hand[0] == treys_hand[0])

# Test set
known_cards = set(treys_hand + board)
print("Known cards set:", known_cards)

deck = Deck()
print("Deck cards type:", type(deck.cards[0]))
print("Deck card == hand card:", deck.cards[0] == treys_hand[0])

# Test remove
original_len = len(deck.cards)
deck.cards = [card for card in deck.cards if card not in known_cards]
print("Deck len after remove:", len(deck.cards), "original:", original_len)

result = evaluar_mano(hand, flop)
print("Result:", result)

# Build a simulation board and opponent hand here for debugging
board = []
deck = Deck()
# remove known
deck.cards = [card for card in deck.cards if card not in known_cards]
deck.shuffle()
sim_board = board + deck.draw(5)
opponent_hand = deck.draw(2)
print("Sim board:", sim_board)
print("Opp hand:", opponent_hand)

# Create evaluator
evaluator = Evaluator()

# Evaluate full hand to reproduce error
try:
    my_score = evaluator.evaluate(sim_board, treys_hand)
    opp_score = evaluator.evaluate(sim_board, opponent_hand)
    print("Scores:", my_score, opp_score)
except Exception as e:
    print("Evaluate raised:", type(e).__name__, e)

# Inspect 5-card combos
all_cards = sim_board + treys_hand
print("All cards (7):", all_cards)

bad_found = False
for combo in combinations(all_cards, 5):
    try:
        val = evaluator._five(list(combo))
    except KeyError as ke:
        bad_found = True
        print("KeyError for combo:", combo)
        try:
            pretty = [Card.int_to_pretty_str(c) for c in combo]
        except Exception:
            pretty = combo
        print("Pretty combo:", pretty)
        print("KeyError:", ke)
        break
    except Exception as e:
        print("Other error for combo", combo, type(e).__name__, e)

if not bad_found:
    print("No combo triggered KeyError in _five()")
