## Statement


Consider a game involving $K$ players. Each player receives three six-sided dice. All players simultaneously roll their three dice and obtain a score defined as the sum of the three outcomes. After this first roll, each player must decide:

   - either to keep this score and end their turn,
   - or to reroll all three dice in an attempt to obtain a better score.

   If a player chooses to reroll, they irrevocably lose their previous score, even if it was higher. Each player may reroll at most twice, meaning they perform between one and three rolls in total. Intermediate scores are kept secret until the end of the game. Once all players have finished, the scores are revealed. The player with the smallest score is declared the loser. In case of a tie for the lowest score, the loser is chosen uniformly at random among those tied.

   


**Questions :**

1. 🌶️${}^{\color{red}2.1}$💻${}^{\color{blue}2.9}$ Determine, as a function of $K,$ a profile of pure strategies (i.e., non-randomized) such that each player plays a best response given the choices of the other players.

2. 🌶️${}^{\color{red}2.2}$ Consider a single player facing a coalition of the $K-1$ other players, and focus on mixed strategies (where actions are selected randomly according to a probability distribution). Show that, without loss of generality, the problem reduces to a zero-sum game of size $120 \times 120$ between two players (the single player versus the coalition).

3. 🌶️${}^{\color{red}2.3}$ Generalizing to $\ell+1$ rolls, show that a single player facing a coalition of the $K-1$ other players can be reduced to a zero-sum game of dimension $\binom{14 + \ell}{\ell} \times \binom{14 + \ell}{\ell}.$

4. 🌶️${}^{\color{red}1.1}$💻${}^{\color{blue}3.3}$ Consider again the fully competitive setting (no coalition). Assume that after each reroll, all players observe the number $L$ of players still active (who have not yet stopped). For three rolls and for all $K \le 100,$ determine a profile of pure strategies such that each player plays a best response given the decisions of the others.

