from GameClass import Game

def test(numGames=200):
    game = Game(0, 4)
    
    # Ielādē visus 6 modeļus
    game.sharedAgent.load()
    
    # Epsilon = 0 — pilnīgi modelis, nav random
    game.sharedAgent.epsilon = 0

    wins = {p.name: 0 for p in game.players}
    scores_total = {p.name: 0 for p in game.players}

    for g in range(numGames):
        game.players[0].playRandom = True  # Bot1 = random

        game.play(False, True)

        for p in game.players:
            scores_total[p.name] += p.score

        scores = {p.name: p.score for p in game.players}
        winner = min(scores, key=scores.get)
        wins[winner] += 1

        game.clearVariables()

        if (g+1) % 50 == 0:
            print(f"Spēle {g+1}/{numGames}...")

    print(f"\nRezultāti pēc {numGames} spēlēm:")
    print(f"{'Bots':<10} {'Uzvaras':<12} {'%':<10} {'Avg score':<12} {'Tips'}")
    print("-" * 55)
    for p in game.players:
        name = p.name
        w = wins[name]
        avg = scores_total[name] / numGames
        label = "RANDOM" if name == "Bot1" else "MODEL"
        print(f"{name:<10} {w:<12} {w/numGames*100:<10.1f} {avg:<12.1f} {label}")

test()