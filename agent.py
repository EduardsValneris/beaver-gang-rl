import torch
import random
import numpy as np
from collections import deque
from constants import VALUE_MAP, OPTION_MAP, REVERSE_VALUE_MAP
from model import Linear_QNet, QTrainer


MAX_MEMORY = 100_000
BATCH_SIZE = 1000
LR = 0.001

MAX_MARGIN = 9.0
MAX_QUALITY = 38


class Agent:
    def __init__(self):
        self.numGames = 0
        self.stateObject = {}
        self.state = []
        self.epsilon = 0
        self.gamma=0.9
        self.currentTurnState = {}
        self.currentTurnOver=False
        self.playRandom = False
        
        #self.allRewardsThisGame = []
        #self.model = Linear_QNet(158,512,109)

        self.models = {
            "m1":  Linear_QNet(158, 256, 3),   # Draw / PickUp / EndGame
            "m2a": Linear_QNet(158, 128, 2),   # Take / DontTake
            "m2b": Linear_QNet(158, 128, 4),   # replace pēc PickUp
            "m3a": Linear_QNet(158, 128, 4),   # replace pēc Draw+Take
            "m3b": Linear_QNet(158, 128, 4),   # inspect
            "m3c": Linear_QNet(158, 256, 80),  # swap
        }
        self.trainers = {
            k: QTrainer(m, lr=LR, gamma=self.gamma)
            for k, m in self.models.items()
        }
        self.memories = {
            k: deque(maxlen=MAX_MEMORY)
            for k in self.models
        }

        # Atpakaļsaderība  memory un model priekš vecā koda
        self.memory = self.memories["m1"]
        self.model  = self.models["m1"]
        self.trainer = self.trainers["m1"]
        self.load()
        




    def get_state(self, game, response=None):

        #state array that PyTorch can take
        self.state=[
            #CurrentTableInformation 5 items
            game.currentPlayerInd,
            int(game.lastLap),
            game.currentLap,
            game.playerCount,
            game.drawn_deck.view(isAi=True),
            
            #adds 6*4 slots, no kurām aizpilda visas zināmās ar kāršu atbilstošajām vērtībām, un ja nav 6 spēlētāji tad ar tukšajām vērtībām
            #currently 5+24 slots taken so 29 state values
            ]
        
        
        for i in range(6):# max player count
            if i < len(game.players):#checks if thats an actual player (meant for instances if less than 6 players, so they fill out empty slots with corresponding values)
                player = game.players[i]
                for card in player.hand:
                    if card.whoKnowValue[game.currentPlayerInd] == True:
                        if isinstance(card.value,int):
                            self.state.append(card.value)
                        else:
                            self.state.append(VALUE_MAP[card.value])
                    else:
                        self.state.append(VALUE_MAP["UnknownCard"])
            else:
                for _ in range(4):
                    self.state.append(VALUE_MAP["emptyPlayerSlot"])

        #somehow now i need to add the values of currentTurnState options
        self.get_current_turn_state(game,response)
        
        
        return self.state

    def get_current_turn_state(self,game, response=None):
        for _ in range(129): #check if correct range
            self.state.append(-6)## -6 jo nulle vajadzīga bija self.state[30] gadījumā, un vērtības no -1 līdz -5 aizņemtas value_map

        
            
        # FIRST LAYER
        if self.currentTurnState.get("firstTurnOption") == None:
            

            canTakeUsedCard = game.drawn_deck.validateTake()
            if game.lastLap == True: 
                if canTakeUsedCard:
                    self.currentTurnState["firstTurnOption"] = ["Draw","PickUp"]
                    self.state[29] = 1
                    self.state[30] = 1
                    self.state[31] = 0
                else:
                    self.currentTurnState["firstTurnOption"] = ["Draw"]
                    self.state[29] = 1
                    self.state[30] = 0
                    self.state[31] = 0
            elif canTakeUsedCard:
            #if canTakeUsedCard == True:
                if game.lastLap == False:
                    if game.currentLap >= 2:#change if u dont want them to end game in x amount of laps
                        self.currentTurnState["firstTurnOption"] = ["Draw","PickUp","EndGame"]
                        self.state[29] = 1
                        self.state[30] = 1
                        self.state[31] = 1
                    else:
                        self.currentTurnState["firstTurnOption"] = ["Draw","PickUp"] 
                        self.state[29] = 1
                        self.state[30] = 1
                        self.state[31] = 0
            else:
                if game.lastLap == False:
                    if game.currentLap >= 2:#change if u dont want them to end game in x amount of laps
                        self.currentTurnState["firstTurnOption"] = ["Draw","EndGame"]
                        self.state[29] = 1
                        self.state[30] = 0
                        self.state[31] = 1
                    else:
                        self.currentTurnState["firstTurnOption"] = ["Draw"]
                        self.state[29] = 1
                        self.state[30] = 0
                        self.state[31] = 0
            return
        
        else:
            self.current_turn_state_refill()
            

        if self.currentTurnState.get("firstResponse") == None:
            self.currentTurnState["firstResponse"] = response
            self.state[32]=OPTION_MAP[response]
            
        # SECOND LAYER
        if (self.currentTurnState.get("secondTurnOption") == None):
            if response == "Draw":
                card = game.deck.draw(True)
                if card <0:
                    self.currentTurnState["drawnCard"] = REVERSE_VALUE_MAP[card]
                else:
                    self.currentTurnState["drawnCard"] = card
                self.currentTurnState["secondTurnOption"] = ["Take","DontTake"]
                self.state[33]=card
                self.state[34]=1
                self.state[35]=1
                


            elif response == "PickUp":
                
                takeCard = game.drawn_deck.take(True)
                
                self.currentTurnState["tookCard"] = takeCard# Should always be int
                
                self.currentTurnState["secondTurnOption"] = ["replaceFirstCard","replaceSecondCard","replaceThirdCard","replaceFourthCard"]
                self.state[33]=takeCard
                self.state[36]=1
                self.state[37]=1
                self.state[38]=1
                self.state[39]=1


            elif response == "EndGame":
                game.gameEnd()
                self.currentTurnOver=True
                self.state[40]=1
                ##make sure ka talak iet next player nevis vins pats turpina ciklaa maukt

            return

        if self.currentTurnState.get("secondResponse") == None:
            self.currentTurnState["secondResponse"] = response
            self.state[41]=OPTION_MAP[response]

        # THIRD LAYER
        if (self.currentTurnState.get("thirdTurnOption") == None) and (self.currentTurnState.get("secondResponse") in ["Take","DontTake"]):
            card = self.currentTurnState.get("drawnCard")
            if response == "Take":
                if isinstance(card, int):
                    self.currentTurnState["thirdTurnOption"] = ["replaceFirstCard","replaceSecondCard","replaceThirdCard","replaceFourthCard"]
                    self.state[42]=1
                    self.state[43]=1
                    self.state[44]=1
                    self.state[45]=1
                else: 
                    if card == "inspect":
                        self.currentTurnState["thirdTurnOption"] = ["inspectFirstCard","inspectSecondCard","inspectThirdCard","inspectFourthCard"]
                        self.state[46]=1
                        self.state[47]=1
                        self.state[48]=1
                        self.state[49]=1
                    elif card == "swap":
                        thirdOption = []
                        for yourCard in ["MyFirst","MySecond","MyThird","MyFourth"]:
                            for playerIndex in range(game.playerCount):
                                if game.players[playerIndex] !=  game.players[game.currentPlayerInd]:
                                    for theirCard in ["TheirFirst","TheirSecond","TheirThird","TheirFourth"]:
                                        thirdOption.append(f"{yourCard}_{playerIndex}_{theirCard}")

                        self.currentTurnState["thirdTurnOption"] = thirdOption
                        for i in range(len(thirdOption)):
                            self.state[50+i]=1

                    elif card == "double chance":
                        game.cards.using_card(card)
                        self.state[130]=1


            elif response == "DontTake":
                game.drawn_deck.add(card)
                self.currentTurnOver=True
                self.state[131]=1

            return



        if (self.currentTurnState.get("thirdTurnOption") == None) and (self.currentTurnState.get("secondResponse") in ["replaceFirstCard","replaceSecondCard","replaceThirdCard","replaceFourthCard"]):    
             
            cardSwapIndex = ["replaceFirstCard","replaceSecondCard","replaceThirdCard","replaceFourthCard"].index(response) 
            usedCard = self.currentTurnState.get("tookCard")
            game.cards.insert_num(usedCard,cardSwapIndex)
            self.currentTurnState["replacedCardOldValue"] = game.players[game.currentPlayerInd].hand[cardSwapIndex].value
            game.cards.insert_num(usedCard,cardSwapIndex)
            game.players[game.currentPlayerInd].hand[cardSwapIndex].lastAction = "pickedUp"
            self.currentTurnOver=True
            self.state[132+cardSwapIndex]=1

            
            return

     
        if self.currentTurnState.get("thirdResponse") == None:
            self.currentTurnState["thirdResponse"] = response
            self.state[136]=OPTION_MAP[response]

        ## Fourth layer, if took drawn card
        if (self.currentTurnState.get("secondResponse") == "Take") and (self.currentTurnState.get("thirdResponse") != None):
            card = self.currentTurnState.get("drawnCard")
            if self.currentTurnState.get("thirdResponse") in ["replaceFirstCard","replaceSecondCard","replaceThirdCard","replaceFourthCard"]:
                cardSwapIndex = ["replaceFirstCard","replaceSecondCard","replaceThirdCard","replaceFourthCard"].index(response)
                self.currentTurnState["replacedCardOldValue"] = game.players[game.currentPlayerInd].hand[cardSwapIndex].value 
                game.cards.using_card(card,cardSwapIndex)
                self.state[137+cardSwapIndex]=1
                

            elif self.currentTurnState.get("thirdResponse") in ["inspectFirstCard","inspectSecondCard","inspectThirdCard","inspectFourthCard"]:
                cardInspectIndex = ["inspectFirstCard","inspectSecondCard","inspectThirdCard","inspectFourthCard"].index(response)
                game.cards.using_card(card,cardInspectIndex)
                self.state[141+cardInspectIndex]=1


            elif self.currentTurnState.get("thirdResponse") in self.currentTurnState.get("thirdTurnOption"):
                parts = response.split("_")
                myCardSwapInd = ["MyFirst","MySecond","MyThird","MyFourth"].index(parts[0])
                playerToSwapIndex = int(parts[1])
                theirCardSwapInd = ["TheirFirst","TheirSecond","TheirThird","TheirFourth"].index(parts[2])
                game.cards.using_card(card,myCardSwapInd,playerToSwapIndex,theirCardSwapInd)
                self.state[145+myCardSwapInd]=1
                self.state[149+playerToSwapIndex]=1
                self.state[153+theirCardSwapInd]=1

            self.currentTurnOver=True
            return


        return self.currentTurnState

    def current_turn_state_refill(self):
            # firstTurnOption
        if self.currentTurnState.get("firstTurnOption"):
            opts = self.currentTurnState["firstTurnOption"]
            self.state[29] = 1 if "Draw" in opts else 0
            self.state[30] = 1 if "PickUp" in opts else 0
            self.state[31] = 1 if "EndGame" in opts else 0

        # firstResponse
        if self.currentTurnState.get("firstResponse"):
            self.state[32] = OPTION_MAP[self.currentTurnState["firstResponse"]]

        # drawnCard
        if self.currentTurnState.get("drawnCard") is not None:
            card = self.currentTurnState["drawnCard"]
            self.state[33] = card if isinstance(card, int) else VALUE_MAP[card]

        # secondTurnOption
        if self.currentTurnState.get("secondTurnOption"):
            opts = self.currentTurnState["secondTurnOption"]
            self.state[34] = 1 if "Take" in opts else 0
            self.state[35] = 1 if "DontTake" in opts else 0
            self.state[36] = 1 if "replaceFirstCard" in opts else 0
            self.state[37] = 1 if "replaceSecondCard" in opts else 0
            self.state[38] = 1 if "replaceThirdCard" in opts else 0
            self.state[39] = 1 if "replaceFourthCard" in opts else 0

        # secondResponse
        if self.currentTurnState.get("secondResponse"):
            self.state[41] = OPTION_MAP[self.currentTurnState["secondResponse"]]

        # thirdTurnOption
        if self.currentTurnState.get("thirdTurnOption"):
            opts = self.currentTurnState["thirdTurnOption"]
            self.state[42] = 1 if "replaceFirstCard" in opts else 0
            self.state[43] = 1 if "replaceSecondCard" in opts else 0
            self.state[44] = 1 if "replaceThirdCard" in opts else 0
            self.state[45] = 1 if "replaceFourthCard" in opts else 0
            self.state[46] = 1 if "inspectFirstCard" in opts else 0
            self.state[47] = 1 if "inspectSecondCard" in opts else 0
            self.state[48] = 1 if "inspectThirdCard" in opts else 0
            self.state[49] = 1 if "inspectFourthCard" in opts else 0
            for i, opt in enumerate(self.currentTurnState["thirdTurnOption"]):
                if opt.startswith("My"):  # swap opcijas
                    self.state[50 + i] = 1

        # thirdResponse
        if self.currentTurnState.get("thirdResponse"):
            self.state[136] = OPTION_MAP[self.currentTurnState["thirdResponse"]]



    def remember(self, state, action, reward, next_state, game_over, model_key=None):
        key = model_key or self._active_model_key()
        self.memories[key].append((state, action, reward, next_state, game_over))

    def train_long_memory(self, model_key=None):
        '''
        if len(self.memory) > BATCH_SIZE:
            mini_sample = random.sample(self.memory,BATCH_SIZE) # atgriež list of touples
        else:
            mini_sample = self.memory

        states,actions,rewards,next_states, game_overs = zip(*mini_sample) ## izdala touple sadala atbilstosajos variables
        self.trainer.train_step(states, actions, rewards, next_states, game_overs)
        '''
        keys = [model_key] if model_key else list(self.models.keys())
        for key in keys:
            mem = self.memories[key]
            if len(mem) < 10:
                continue
            batch = random.sample(list(mem), min(BATCH_SIZE, len(mem)))
            s, a, r, ns, d = zip(*batch)
            self.trainers[key].train_step(s, a, r, ns, d)




    def train_short_memory(self, state, action, reward, next_state, game_over, model_key=None):
        key = model_key or self._active_model_key()
        self.trainers[key].train_step(state, action, reward, next_state, game_over)


    def _active_model_key(self):
        """Atgriež aktīvā modeļa atslēgu atkarībā no currentTurnState."""
        ts = self.currentTurnState
        if ts.get("firstResponse") is None:
            return "m1"
        if ts.get("secondResponse") is None:
            return "m2a" if ts.get("firstResponse") == "Draw" else "m2b"
        drawn = ts.get("drawnCard")
        if drawn == "inspect":
            return "m3b"
        if drawn == "swap":
            return "m3c"
        return "m3a"



    def get_action(self, state,playRandom=False):
        self.epsilon = max(5, 80 - (self.numGames/5)) ## līdzsvars starp izpēti un zināšanā
        
        final_move = []
        for i in range(109):
            final_move.append(0)


        options = (
            self.currentTurnState.get("thirdTurnOption") or
            self.currentTurnState.get("secondTurnOption") or
            self.currentTurnState.get("firstTurnOption") or []
        )

        available = [OPTION_MAP[opt] for opt in options]


        if  playRandom == True or random.randint(0,100) < self.epsilon:
            move = random.choice(available)
            final_move[move] = 1
            return final_move
        

        key = self._active_model_key()
        model = self.models[key]
        '''
        else:
            state0 = torch.tensor(state, dtype=torch.float)##parvers viendimensiju massiva ko var ievadit modeli
            prediction = self.model(state0)

            prediction = prediction.detach().numpy()
            for i in range(109):
                if i not in available:
                    prediction[i] = float('-inf') #modelis atgrieza pilnu massivu ar izvertetam vertiba [0.13123,12113123,-13123123,0.20,0.00], un ja nav vertiba aivalable, vinu overwritos ar loti mazu negativu ciparu ka tam nekad nebus lielaka vertiba

            move=  np.argmax(prediction)
            final_move[move] = 1
        return final_move
        '''
        local_actions = self._local_actions(key, options)
        state0 = torch.tensor(state, dtype=torch.float)
        pred = model(state0).detach().numpy()


        for i in range(len(pred)):
            if i not in local_actions:
                pred[i] = float('-inf')

        local_move = int(np.argmax(pred))
        # Pārvērš lokālo indeksu globālajā
        global_move = self._local_to_global(key, local_move, options)
        final_move[global_move] = 1
        return final_move
    
    def _local_actions(self, key, options):
        """Pieejamie lokālie indeksi šim modelim."""
        sizes = {"m1": 3, "m2a": 2, "m2b": 4, "m3a": 4, "m3b": 4, "m3c": 80}
        return list(range(min(len(options), sizes[key])))

    def _local_to_global(self, key, local_idx, options):
        """Lokālais indekss → globālais OPTION_MAP indekss."""
        if local_idx < len(options):
            return OPTION_MAP[options[local_idx]]
        return OPTION_MAP[options[0]]


    def save(self, path='bebri'):
        import os
        os.makedirs('model', exist_ok=True)
        for key, model in self.models.items():
            model.save(f'{path}_{key}.pth')
    

    def get_hand_state(self, game):
        player = game.players[game.currentPlayerInd]
        known, unknown, action = [], 0, 0
        for card in player.hand:
            if isinstance(card.value, int) and card.whoKnowValue[game.currentPlayerInd]:
                known.append(card.value)
            elif isinstance(card.value, str) and card.whoKnowValue[game.currentPlayerInd]:
                action += 1
            else:
                unknown += 1
        return known, unknown, action

    def hand_quality(self, known, unknown, action):
        known_sum = sum(known) if known else 0
        return known_sum + unknown * 4.5 + action * 7.0
    

    def load(self, path='bebri'):
        import os
        for key, model in self.models.items():
            f = f'model/{path}_{key}.pth'
            if os.path.exists(f):
                model.load_state_dict(torch.load(f, weights_only=True))
                print(f"Ielādēts: {f}")
            else:
                print(f"Nav atrasts: {f}")