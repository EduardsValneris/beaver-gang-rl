from PlayerClass import Player


class HumanPlayer(Player):

    def __init__(self, name, game, index ):
        isAi = False
        super().__init__(name, game,index,isAi)


    def take_turn(self):

        if len(self.game.drawn_deck.drawn_cards) != 0:
            print("top of drawn cards : " + str(self.game.drawn_deck.view()))
        self.load_choice()

        choice = input()
        if choice== "1":
            card = self.game.deck.draw()
            print("Paceltā kārts: " + str(card))
            print("ieraksti 1 lai lietotu kārti"+"\nieraksti 2 lai noliktu kārti")
            choicePickedCard = input()
            if choicePickedCard == "1":
                self.game.cards.using_card(card)

            elif choicePickedCard == "2":
                self.game.drawn_deck.add(card)


        elif choice == "2":
            print("kuru kārti mainīsi savā rokā (1-4)?")
            cardSwapInd= int(input())
            usedCard = self.game.drawn_deck.take()
            self.game.cards.insert_num(usedCard,cardSwapInd)
            self.game.players[self.game.currentPlayerInd].hand[cardSwapInd].lastAction = "pickedUp"

        elif choice == "3":
            self.game.gameEnd()

    def load_choice(self):
            print("ieraksti 1 lai paceltu kārti no slēptās kavas")
            if self.game.drawn_deck.validateTake() == True:
                print("ieraksti 2 lai paceltu kārti no lietotās kavas")
            if self.game.lastLap==False:
                print("ieraksti 3 lai sāktu pēdējo apli")


    def clearHand(self):
        self.hand=[]