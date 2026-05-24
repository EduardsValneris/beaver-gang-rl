class Cards:
    def __init__(self,game):
        self.game = game
        self.didAction = False

    def using_card(self,card,cardSwapIndex=None,playerIndex=None,theirCardIndex=None):
        self.didAction= True
        if isinstance(card, int):
            if cardSwapIndex is None:
                print("kuru kārti aizvietosi (1-4)?")
                cardSwapIndex = int(input())-1
            self.insert_num(card,cardSwapIndex)
            self.game.players[self.game.currentPlayerInd].hand[cardSwapIndex].lastAction="drawn"
        else: self.action_card(card, cardSwapIndex,playerIndex,theirCardIndex)
        



    def insert_num(self,newCard,cardSwapIndex):
        handCard = self.game.players[self.game.currentPlayerInd].hand[cardSwapIndex]

        oldCard = handCard.value
        handCard.value = newCard
        for player in range(len(handCard.whoKnowIndex)):
            handCard.whoKnowIndex[player] = True
        handCard.whoKnowValue[self.game.currentPlayerInd] = True

        self.game.drawn_deck.add(oldCard)


    def action_card(self,action, lookIndex=None,playerIndex=None,theirCardIndex=None):
        self.action=action
        

        if self.action == "inspect":
            self.inspect_function(lookIndex)
            self.game.drawn_deck.add(action)

        elif self.action == "swap":
            self.swap_function(lookIndex,playerIndex,theirCardIndex)
            self.game.drawn_deck.add(action)

        elif self.action == "double chance":
            self.double_function(action)
            

    def inspect_function(self,lookIndex=None):
        currentPlayer = self.game.players[self.game.currentPlayerInd]

        if lookIndex is None:
            print("kuru no savām kārtīm aplūkosi (1-4)?")
            lookIndex = int(input())-1
        print(currentPlayer.hand[lookIndex].value)
        currentPlayer.hand[lookIndex].whoKnowValue[self.game.currentPlayerInd]=True
        currentPlayer.hand[lookIndex].wasInspected = True
        
        
            
    def swap_function(self,myCardIndex=None,playerIndex=None,theirCardIndex=None):
        currentPlayer =self.game.players[self.game.currentPlayerInd]
       
        if myCardIndex is None:
            print("kuru no savām kārtīm mainīsi (1-4)?")
            myCardIndex = int(input())-1


        if playerIndex is None:
            print("Ar kuru no spēlētājiem (1-"+str(len(self.game.players)))
            for player in range(len(self.game.players)):
                if self.game.players[player] !=  currentPlayer:
                    print(str(player+1) +": "+ self.game.players[player].name)

            playerIndex =int(input())-1
        
        if theirCardIndex is None:
            print("kuru kārti (1-4)?")
            theirCardIndex = int(input())-1

        otherPlayer = self.game.players[playerIndex]

        cardA = currentPlayer.hand[myCardIndex] 
        cardB = otherPlayer.hand[theirCardIndex] 

        currentPlayer.hand[myCardIndex] =cardB
        otherPlayer.hand[theirCardIndex] = cardA


        otherPlayer.hand[theirCardIndex].index = theirCardIndex
        otherPlayer.hand[theirCardIndex].owner = otherPlayer.name
        otherPlayer.hand[theirCardIndex].lastOwner = currentPlayer.name
        otherPlayer.hand[theirCardIndex].lastAction = "swap"
            


        currentPlayer.hand[myCardIndex].index = myCardIndex
        currentPlayer.hand[myCardIndex].owner = currentPlayer.name
        currentPlayer.hand[myCardIndex].lastOwner = otherPlayer.name
        currentPlayer.hand[myCardIndex].lastAction = "swap"

        for player in range(self.game.playerCount):
            currentPlayer.hand[myCardIndex].whoKnowIndex[player] = True
            otherPlayer.hand[theirCardIndex].whoKnowIndex[player] = True

    def double_function(self,card):
        self.game.drawn_deck.add(card)
        self.didAction=False
        
        for turns in range(2):
            print("Double Chance gājiens: "+str(turns+1))
            if len(self.game.deck.cards)<1:
                self.game.deck.refill()
            self.game.players[self.game.currentPlayerInd].take_turn()
            if self.didAction==True:
                break
            self.didAction= False

        #check if didAction actually resets like intended, and check would like a 2 in a row double action would work correctly (should)

