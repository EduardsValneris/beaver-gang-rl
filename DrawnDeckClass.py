from constants import VALUE_MAP

class DrawnDeck:
    def __init__(self):
        self.drawn_cards = []

    def add(self, card):
        self.drawn_cards.append(card)

    def validateTake(self):
        if (len(self.drawn_cards) != 0) and (isinstance(self.drawn_cards[-1], int)):
            return True
        return False    

    def take(self,isAi=False):
        card = self.drawn_cards.pop()

        if isAi:
                if isinstance(card, int):
                    return card          
                else:
                    return VALUE_MAP[card]  
            
        return card

    def view(self,isAi=False):
            if len(self.drawn_cards) == 0:
                return 0 
               
            card = self.drawn_cards[-1]
            
    
            if isAi:
                if isinstance(card, int):
                    return card          
                else:
                    return VALUE_MAP[card]  
            
            return card
    
    def clear(self):
        self.drawn_cards = []