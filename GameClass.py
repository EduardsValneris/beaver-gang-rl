from typing import List
from HumanPlayerClass import HumanPlayer
from PlayerClass import Player
from AiPlayerClass import AiPlayer
from DeckClass import Deck
from DrawnDeckClass import DrawnDeck
from CardsClass import Cards
from HandCardClass import HandCard
import random
from agent import Agent

class Game:
    def __init__(self,playerCount,aiPlayerCount):

        self.deck = Deck(self)
        self.drawn_deck = DrawnDeck()
        self.currentPlayerInd = 0
        self.game_over = False
        self.players: List[Player] =[]
        self.sharedAgent = Agent()
        self.cards = Cards(self)
        for i in range(playerCount):
            self.players.append(HumanPlayer("Player"+str(i+1),self,i))
        for i in range(aiPlayerCount):
            self.players.append(AiPlayer("Bot"+str(i+1),self,playerCount+i,self.sharedAgent))
        self.playerCount = len(self.players)
        self.lastLap = False
        self.currentLap = 0

        
    def change_player_count(self):
        aiCount = random.randint(2,6)
        self.players: List[Player] =[]
        for i in range(aiCount):
            self.players.append(AiPlayer("Bot"+str(i+1),self,i,self.sharedAgent))
        self.playerCount = len(self.players)
        print("player count this game is: "+ str(self.playerCount))


    def deal_cards(self):
        for player in self.players:
            for index in range(4):
                card = self.deck.draw()
                player.hand.append(HandCard(self.playerCount,card,index,player))
                  
            self.updateOwnCardState(player.index,0)
            self.updateOwnCardState(player.index,3)
            if player.isAi == False:    
                print(str(player.name)+" ")
                for i in range(4):
                    if player.hand[i].whoKnowValue[self.currentPlayerInd] == True:
                        print(str(player.hand[i].value) +" ")
                    else:
                        print("x ")
            

    
    def play(self,train=False,test = False):
        if train:
           self.change_player_count()
           #pass

        if self.playerCount>6:
            print("par daudz spēlētāju (2-6)")
            return
        elif self.playerCount<2:
            print("par maz spēlētāju (2-6)")
            return

        
        leftTurnCount = len(self.players) 
        self.deal_cards()

        while not self.game_over:

            if self.currentPlayerInd == 0:
                self.currentLap+=1
                print("aplis: " + str(self.currentLap))

            self.display(train or test,1)## displays only if its trianing
            current_player = self.players[self.currentPlayerInd]
            isRandom = hasattr(current_player, 'playRandom') and current_player.playRandom
            current_player.take_turn(isRandom)
            if self.lastLap == True:
                leftTurnCount =  leftTurnCount - 1
                if leftTurnCount == 0:
                    self.game_over = True

            self.display(train or test,2)
            
            self.next_player()

        
        for  current_player in self.players:
                current_player.calcScore()

        """
        if train:
            scores = sorted([p.score for p in self.players])
            player_count= self.playerCount
            for player in self.players:
                if player.isAi:
                    print(f"{player.name}: episodeMemory garums = {len(player.episodeMemory)}")
                    if len(player.episodeMemory) > 0:
                        sample = player.episodeMemory[0]
                        print(f"  step_reward piemērs: {sample[3]}")
                        print(f"  turn_actions[0] summa: {sum(sample[1][0])}")
                    placement = scores.index(player.score) + 1
                    placement_reward = ((player_count - placement) / (player_count - 1)) * 100 - 50
                    
                    n = len(player.episodeMemory)
                    for i, (state, turn_actions, next_state, step_reward) in enumerate(player.episodeMemory):
                        done = (i == n - 1)
                        steps_to_end = n - i

                        #her_signal = placement_reward * (0.95 ** steps_to_end)
                        combined =  placement_reward + step_reward 

                        player.agent.remember(state, turn_actions[0], combined, next_state, done)#tikai pirmais lēmums
                    
                    player.episodeMemory = []  #  reset   

            for _ in range(10):  
                self.sharedAgent.train_long_memory()
               
        """
        

        if train == False and test == False:
            print("ievadi 1 vai 2, kur 1 beigt spēli, 2 restartē to")
            endProgram = input()
            if endProgram == "1":
                return
            elif endProgram =="2":
                self.restart()

        
    def next_player(self):
        self.currentPlayerInd = (self.currentPlayerInd + 1) % len(self.players)
        

    def display(self,train,state): #ai generated izvade terminalii

        if train == False:
            return
        
        current_player = self.players[self.currentPlayerInd]

        if state == 1:
            print(f"\n{'='*30}")
            print(f">>> {current_player.name} gājiens sākas <<<")
            
            # roka
            hand_str = " | ".join(str(card.value) for card in current_player.hand)
            print(f"Roka: {hand_str}")
            
            # drawn deck
            if len(self.drawn_deck.drawn_cards) > 0:
                print(f"Drawn deck augša: {self.drawn_deck.view()}")
            else:
                print("Drawn deck: tukšs")

        else:  # state == 2
            print(f"\n--- {current_player.name} gājiens beidzies ---")
            
            # roka pēc gājiena
            hand_str = " | ".join(str(card.value) for card in current_player.hand)
            print(f"Roka: {hand_str}")

            # drawn deck
            if len(self.drawn_deck.drawn_cards) > 0:
                print(f"Drawn deck augša: {self.drawn_deck.view()}")
            else:
                print("Drawn deck: tukšs")

            # agent statistika
            if current_player.isAi:
                agent = current_player.agent

                # known score
                knownScore = sum(
                    card.value for card in current_player.hand
                    if isinstance(card.value, int) and card.whoKnowValue[self.currentPlayerInd]
                )
                unknownCount = sum(
                    1 for card in current_player.hand
                    if not card.whoKnowValue[self.currentPlayerInd]
                )
                actionCount = sum(
                    1 for card in current_player.hand
                    if isinstance(card.value, str) and card.whoKnowValue[self.currentPlayerInd]
                )

                print(f"Zināmais score: {knownScore}")
                print(f"Nezināmas kārtis: {unknownCount}")
                print(f"Action kārtis rokā: {actionCount}")
                print(f"Spēles skaits: {agent.numGames}")
                print(f"Atmiņas izmērs: {len(agent.memory)}")
                print(f"Epsilon: {agent.epsilon}")
            print(f"{'='*30}")

    def gameEnd(self):
        self.lastLap = True
        return self.lastLap
    

    def restart(self):
        self.clearVariables()
        self.play()

    def clearVariables(self):
        self.drawn_deck.clear()
        self.deck.reset()
        self.game_over = False
        self.lastLap = False
        self.currentLap = 0
        self.currentPlayerInd = 0
        for player in self.players:
            player.hand = []
            player.score=0
            if player.isAi:
                player.episodeMemory = []
                player.previousHandQuality = None


    def showAllCards(self):
        for player in self.players:
            print(player.name + " hand: " + str(player.hand[0].value) +" "+str(player.hand[1].value)+" " +str(player.hand[2].value)+" "+ str(player.hand[3].value))



    def updateOwnCardState(self, player_index, cardInd):
        player = self.players[player_index]
        player.hand[cardInd].whoKnowValue[player.index] = True
        player.hand[cardInd].whoKnowIndex[player.index] = True



if __name__ == "__main__": 
    game = Game(1,3)
    game.play()