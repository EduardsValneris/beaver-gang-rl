from GameClass import Game
import matplotlib.pyplot as plt

plt.ion()

def plot(all_scores, mean_scores, best_scores, all_rewards):
    plt.figure(1)
    plt.clf()
    
    ax1 = plt.subplot(2, 1, 1)
    ax1.set_title("Score (mazāks = labāk)")
    ax1.plot(all_scores, label="Score", alpha=0.6)
    ax1.plot(mean_scores, label="Vidējais")
    ax1.plot(best_scores, linestyle="--", label="Labākais")
    ax1.legend()
    
    ax2 = plt.subplot(2, 1, 2)
    ax2.set_title("Rewards (lielāks = labāk)")
    ax2.plot(all_rewards, label="Reward", color="green", alpha=0.6)
    if len(all_rewards) > 10:
        smoothed = [sum(all_rewards[max(0,i-10):i+1])/min(i+1,10) for i in range(len(all_rewards))]
        ax2.plot(smoothed, label="Smoothed", color="darkgreen", linewidth=2)
    ax2.legend()
    
    plt.tight_layout()
    plt.pause(0.001)

def train():
    game = Game(0, 2)
    all_scores = []
    mean_scores = []
    best_scores = []
    all_rewards = []

    plt.figure(figsize=(10, 6))

    while True:
        game.play(train=True)

        avg = sum(p.score for p in game.players) / len(game.players)
        all_scores.append(avg)
        mean = sum(all_scores) / len(all_scores)
        mean_scores.append(round(mean, 2))
        best_scores.append(avg if len(best_scores) == 0 else min(best_scores[-1], avg))

        all_mem = []
        for mem in game.sharedAgent.memories.values():
            all_mem.extend(list(mem)[-5:])
        avg_reward = sum(m[2] for m in all_mem) / len(all_mem) if all_mem else 0
        all_rewards.append(round(avg_reward, 3))

        for p in game.players:
            if p.isAi:
                scores = sorted([pl.score for pl in game.players])
                placement = scores.index(p.score) + 1
                print(f"{p.name}: score={p.score} vieta={placement}")

        plot(all_scores, mean_scores, best_scores, all_rewards)

        game.sharedAgent.numGames += 1
        game.sharedAgent.train_long_memory()
        game.sharedAgent.save()

        game.clearVariables()


if __name__ == "__main__":
    try:
        train()
    except Exception as e:
        print(f"Kļūda: {e}")
        import traceback
        traceback.print_exc()