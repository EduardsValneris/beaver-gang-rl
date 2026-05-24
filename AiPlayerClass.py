from abc import ABC
from typing import Any, Dict
from PlayerClass import Player
from agent import Agent
from constants import ALL_ACTIONS, OPTION_MAP




class AiPlayer(Player):
    def __init__(self, name, game,index,agent):
        isAi = True
        self.previousHandQuality = None
        self.finalReward = 0
        super().__init__(name, game,index, isAi)
        self.agent = agent
        #self.agent.lastReward = None
        #self.episodeMemory = []
        self.playRandom = False
        


    def initialize_hand_quality(self):
        knownCards, unknownCount, actionCount = self.agent.get_hand_state(self.game)
        self.previousHandQuality = self.agent.hand_quality(knownCards, unknownCount, actionCount)


    def take_turn(self,playRandom = False):
        self.agent.currentTurnOver = False
        self.agent.currentTurnState={}
        knownCards, unknownCount, actionCount = self.agent.get_hand_state(self.game)
        self.previousHandQuality = self.agent.hand_quality(knownCards, unknownCount, actionCount)

        state_old  = self.agent.get_state(self.game)
        #firstMoveState = list(state_old)
        topDrawnDeckCard=state_old[4]

        first_action_local = None
        first_state = None
        first_model_key = None
        first_options = None

        while not self.agent.currentTurnOver:
            # Nolasa aktīvo modeli UN pieejamās opcijas PIRMS get_action
            model_key = self.agent._active_model_key()
            options = (
                self.agent.currentTurnState.get("thirdTurnOption") or
                self.agent.currentTurnState.get("secondTurnOption") or
                self.agent.currentTurnState.get("firstTurnOption") or []
            )

            action_global = self.agent.get_action(state_old, playRandom)
            action_index = action_global.index(1)
            response = ALL_ACTIONS[action_index]


            print(f"  model={model_key} | options={options} | response={response}")
    
            action_local = self._to_local_action(model_key, action_global, options)
            print(f"  local_action={action_local}")



            state_before = list(state_old)
            state_new = self.agent.get_state(self.game, response)

            # Lokālais action vektors šim modelim
            action_local = self._to_local_action(model_key, action_global, options)

            if first_action_local is None:
                # Saglabā pirmo soli — reward vēlāk
                first_action_local = action_local
                first_state = state_before
                first_model_key = model_key
                first_options = options
            else:
                # Mid-turn solis — tūlītējs reward
                reward = self._mid_reward(model_key, response)
                self.agent.remember(state_before, action_local, reward,
                                    list(state_new), self.game.game_over, model_key)
                self.agent.train_short_memory(state_before, action_local, reward,
                                            list(state_new), self.game.game_over, model_key)

            state_old = state_new

        # Gājiena beigas — pirmajam solim piešķir first_layer_reward
        first_reward = self._first_reward(topDrawnDeckCard)
        self.agent.remember(first_state, first_action_local, first_reward,
                            list(state_new), self.game.game_over, first_model_key)
        self.agent.train_short_memory(first_state, first_action_local, first_reward,
                                    list(state_new), self.game.game_over, first_model_key)
        print(self.agent.currentTurnState)
        


        """

        newKnownCards, newUnknownCount, newActionCount = self.agent.get_hand_state(self.game)
        curr_quality = self.agent.hand_quality(newKnownCards, newUnknownCount, newActionCount)
        step_reward = self.previousHandQuality - curr_quality
        self.episodeMemory.append((firstMoveState, turn_actions, state_new, step_reward))
        self.previousHandQuality = curr_quality
        print(self.agent.currentTurnState)"""
        #########saglabā iekš episode memory, state veco, action, jauno state un reward (dense), vēlāk pēc spēles kad zinās placement score, tie tiks pievienoti remember masīvam ar atjaunotu stepReward

        #reward = self.agent.calculate_reward(self.game,topDrawnDeckCard)
        #self.agent.lastReward= reward
        #print("reward for this player turn: "+str(reward))
        #self.agent.allRewardsThisGame.append(reward)
        #self.agent.remember(state_old, action, reward, state_new, self.game.game_over)##aizpildi properties
        # self.agent.train_short_memory(state_old, action, reward, state_new, self.game.game_over)##aizpildi properties
        


    def _to_local_action(self, model_key, action_global, options):
        """Pārvērš 109-elem global action → lokālo modeļa vektoru."""
        sizes = {"m1": 3, "m2a": 2, "m2b": 4, "m3a": 4, "m3b": 4, "m3c": 80}
        size = sizes[model_key]
        local = [0] * size
        global_idx = action_global.index(1)
        response = ALL_ACTIONS[global_idx]

        if model_key == "m1":
            fixed = {"Draw": 0, "PickUp": 1, "EndGame": 2}
            local[fixed[response]] = 1
            return local
        for i, opt in enumerate(options):
            if OPTION_MAP[opt] == global_idx and i < size:
                local[i] = 1
                return local
        local[0] = 1  # fallback
        return local

    def _first_reward(self, topDrawnDeckCard):
        """Reward m1 (Draw/PickUp/EndGame) — aprēķina pēc pilna gājiena."""
        ts = self.agent.currentTurnState
        first = ts.get("firstResponse")
        can_pickup = "PickUp" in ts.get("firstTurnOption", [])

        if first == "EndGame":
            return self._endgame_reward()

        if first == "PickUp":
            took = ts.get("tookCard")
            old = ts.get("replacedCardOldValue")
            if not isinstance(took, int):
                return 0.0
            # Salīdzina ar Draw alternatīvu (vidēji 4.5)
            pickup_gain = (old if isinstance(old, int) else 7) - took
            return float(pickup_gain - ((old if isinstance(old, int) else 7) - 4.5))

        if first == "Draw":
            drawn = ts.get("drawnCard")
            second = ts.get("secondResponse")
            old = ts.get("replacedCardOldValue")

            if second == "DontTake":
                if not isinstance(drawn, int):
                    return 0.5  # noraidīja action karti
                known, _, _ = self.agent.get_hand_state(self.game)
                if not known:
                    return 0.0
                worst = max(known)
                reward = (drawn - worst) / 9.0
                # Ja bija PickUp pieejams — sods ja PickUp būtu labāks
                if can_pickup and isinstance(topDrawnDeckCard, int):
                    reward -= (worst - topDrawnDeckCard) / 9.0 * 0.5
                return reward

            if second == "Take":
                if isinstance(drawn, int) and isinstance(old, int):
                    draw_gain = old - drawn
                    if can_pickup and isinstance(topDrawnDeckCard, int):
                        pickup_gain = old - topDrawnDeckCard
                        return float(draw_gain - pickup_gain)
                    return float(draw_gain)
                if drawn == "inspect":
                    _, unknown, _ = self.agent.get_hand_state(self.game)
                    return float(unknown) * 1.0
                if drawn == "swap":
                    return self._swap_reward()
                if drawn == "double chance":
                    return 3.0
        return 0.0

    def _mid_reward(self, model_key, response):
        """Reward mid-turn soļiem (m2a, m2b, m3a, m3b, m3c)."""
        ts = self.agent.currentTurnState
        known, _, _ = self.agent.get_hand_state(self.game)

        if model_key == "m2a":  # Take / DontTake
            drawn = ts.get("drawnCard")
            if not known or not isinstance(drawn, int):
                return 0.0
            worst = max(known)
            if response == "Take":
                return (worst - drawn) / 9.0
            else:
                return (drawn - worst) / 9.0

        if model_key in ("m2b", "m3a"):
            old = ts.get("replacedCardOldValue")
            new = ts.get("drawnCard") or ts.get("tookCard")
            if isinstance(old, int) and isinstance(new, int):
                improvement = old - new  # pozitīvs = labi (nomainījām augstu ar zemu)
                return float(improvement) / 9.0  # normalizē
            if not isinstance(old, int) and isinstance(new, int):
                return (4.5 - new) / 9.0  # nomainīja action karti — salīdzina ar vidējo
            return 0.0

        if model_key == "m3b":  # inspect
            _, unknown, _ = self.agent.get_hand_state(self.game)
            return float(unknown) * 1.0

        if model_key == "m3c":  # swap
            return self._swap_reward()

        return 0.0

    def _endgame_reward(self):
        known, unknown, action = self.agent.get_hand_state(self.game)
        my_score = sum(known) + unknown * 4.5

        if my_score > 15:
            return -5.0

        others = []
        for i, p in enumerate(self.game.players):
            if i == self.game.currentPlayerInd:
                continue
            k, u, a = [], 0, 0
            for card in p.hand:
                if isinstance(card.value, int) and card.whoKnowValue[self.game.currentPlayerInd]:
                    k.append(card.value)
                elif isinstance(card.value, str) and card.whoKnowValue[self.game.currentPlayerInd]:
                    a += 1
                else:
                    u += 1
            others.append(sum(k) + u * 4.5)

        avg_other = sum(others) / len(others) if others else my_score
        return float(max(-5, min(5, avg_other - my_score)))

    def _swap_reward(self):
        ts = self.agent.currentTurnState
        third = ts.get("thirdResponse")
        if not third:
            return 0.0
        parts = third.split("_")
        if len(parts) != 3:
            return 0.0
        my_idx = ["MyFirst", "MySecond", "MyThird", "MyFourth"].index(parts[0])
        pi = int(parts[1])
        their_idx = ["TheirFirst", "TheirSecond", "TheirThird", "TheirFourth"].index(parts[2])
        my_card = self.game.players[self.game.currentPlayerInd].hand[my_idx]
        their_card = self.game.players[pi].hand[their_idx]
        my_val = my_card.value if isinstance(my_card.value, int) else 7
        their_val = their_card.value if isinstance(their_card.value, int) else 7
        return (my_val - their_val) / 9.0








 







 
        