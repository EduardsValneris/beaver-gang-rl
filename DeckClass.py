import random
from constants import VALUE_MAP


class Deck:
    def __init__(self, game):
        self.game = game
        self.cards = [
                0, 0, 0, 0,
                1, 1, 1, 1,
                2, 2, 2, 2,
                3, 3, 3, 3,
                4, 4, 4, 4,
                5, 5, 5, 5,
                6, 6, 6, 6,
                7, 7, 7, 7,
                8, 8, 8, 8,
                9, 9, 9, 9, 9, 9, 9, 9, 9,
                "inspect", "inspect", "inspect", "inspect", "inspect", "inspect", "inspect",
                "swap", "swap", "swap", "swap", "swap", "swap", "swap", "swap", "swap",
                "double chance", "double chance", "double chance", "double chance", "double chance"
            ]
        random.shuffle(self.cards) 
        


    def draw(self,isAi=False):
        if len(self.cards)<1:
            self.refill()

        card = self.cards.pop()
    
        if isAi:
            if isinstance(card, int):
                return card          
            else:
                return VALUE_MAP[card]  
        
        return card



    
    
    def shufle(self):
        random.shuffle(self.cards)

    def refill(self):
        topCard = self.game.drawn_deck.take()
        # move all remaining drawn cards into this deck
        if len(self.game.drawn_deck.drawn_cards) > 0:
            self.cards.extend(self.game.drawn_deck.drawn_cards)
        self.game.drawn_deck.clear()
        self.shufle()
        self.game.drawn_deck.add(topCard)

    def reset(self):
        # Reinitialize the deck to full set and shuffle
        self.cards = [
                0, 0, 0, 0,
                1, 1, 1, 1,
                2, 2, 2, 2,
                3, 3, 3, 3,
                4, 4, 4, 4,
                5, 5, 5, 5,
                6, 6, 6, 6,
                7, 7, 7, 7,
                8, 8, 8, 8,
                9, 9, 9, 9, 9, 9, 9, 9, 9,
                "inspect", "inspect", "inspect", "inspect", "inspect", "inspect", "inspect",
                "swap", "swap", "swap", "swap", "swap", "swap", "swap", "swap", "swap",
                "double chance", "double chance", "double chance", "double chance", "double chance"
            ]
        random.shuffle(self.cards)