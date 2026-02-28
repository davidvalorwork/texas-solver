from treys import Card

# Mapeos para convertir tu formato a treys
RANK_MAP = {
    0: '2',
    1: '3',
    2: '4',
    3: '5',
    4: '6',
    5: '7',
    6: '8',
    7: '9',
    8: 'T',
    9: 'J',
    10: 'Q',
    11: 'K',
    12: 'A'
}

SUIT_MAP = {
    0: 'c',  # clubs
    1: 'd',  # diamonds
    2: 'h',  # hearts
    3: 's'   # spades
}

def convert_card_to_treys(card_str):
    """
    Convierte una carta de tu formato 'numero.palo' a objeto Card de treys.
    Ejemplo: '12.0' -> Card('Ac')
    """
    if '.' not in card_str:
        raise ValueError(f"Formato inválido: {card_str}. Debe ser 'numero.palo'")
    
    rank_str, suit_str = card_str.split('.')
    rank = int(rank_str)
    suit = int(suit_str)
    
    if rank not in RANK_MAP:
        raise ValueError(f"Rank inválido: {rank}")
    if suit not in SUIT_MAP:
        raise ValueError(f"Suit inválido: {suit}")
    
    treys_str = RANK_MAP[rank] + SUIT_MAP[suit]
    return Card.new(treys_str)

def convert_hand_to_treys(hand_list):
    """
    Convierte una lista de cartas en tu formato a lista de objetos Card de treys.
    """
    return [convert_card_to_treys(card) for card in hand_list]
