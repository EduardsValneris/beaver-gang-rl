class HandCard:
    def __init__(self,playerCount,value,index,player):
        self.value = value
        self.index = index
        self.owner = player


        self.whoKnowValue = []
        self.whoKnowIndex = []
        for i in range(playerCount):
            self.whoKnowValue.append(False)
            self.whoKnowIndex.append(False)

        self.lastOwner = None
        self.wasInspected = False
        self.lastAction =  "deal"
        