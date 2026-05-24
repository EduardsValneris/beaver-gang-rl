from abc import abstractmethod


class Player:
    def __init__(self, name,  game, index, isAi):
        self.name = name
        self.index = index
        self.score = 0
        self.hand = []
        self.game= game
        self.isAi = isAi

    @abstractmethod
    def take_turn(self):
        pass

    def calcScore(self):
        for card in self.hand:
            if isinstance(card.value, int):
                self.score = self.score + card.value
            else:
                while isinstance(card.value, str):
                    topCard = self.game.deck.draw()
                    self.game.cards.insert_num(topCard,card.index)
                    card.value = topCard
                    
                self.score = self.score + card.value
            
        print(self.name, ": ",self.score)