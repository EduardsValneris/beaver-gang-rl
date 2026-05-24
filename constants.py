##Šīs vērtibas vajadzīgas lai pārveidotu state objektu uz state 1D array ar skaitliskām vērtībam ko var iebarot pyTorch modelim

VALUE_MAP = {
    "inspect": -1,
    "swap": -2,
    "double chance": -3,
    "UnknownCard":-4,
    "emptyPlayerSlot":-5
}

REVERSE_VALUE_MAP = {
    -1: "inspect",
    -2: "swap",
    -3: "double chance",
    -4: "UnknownCard",
    -5: "emptyPlayerSlot"
}


ALL_ACTIONS = [
    "Draw",              # 0
    "PickUp",            # 1
    "EndGame",           # 2
    "Take",              # 3
    "DontTake",          # 4
    "replaceFirstCard",  # 5
    "replaceSecondCard", # 6
    "replaceThirdCard",  # 7
    "replaceFourthCard", # 8
    "inspectFirstCard",  # 9
    "inspectSecondCard", # 10
    "inspectThirdCard",  # 11
    "inspectFourthCard", #12
]

for myCard in ["MyFirst","MySecond","MyThird","MyFourth"]:
    for playerIndex in range(6):
          # max 5 pretinieki
        for theirCard in ["TheirFirst","TheirSecond","TheirThird","TheirFourth"]:
            ALL_ACTIONS.append(f"{myCard}_{playerIndex}_{theirCard}")


OPTION_MAP = {action: i for i, action in enumerate(ALL_ACTIONS)}

