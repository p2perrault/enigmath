## Statement


Consider the following game: $n$ players face the devil.  
The devil places on each player’s head a hat labelled with an integer between $0$ and $n-1.$ The numbers may repeat.

Each player can observe all other players’ hats, except their own, and no communication is allowed.

Before the game begins, the players may agree on a common strategy. Then, each player must privately guess the number written on their own hat.




**Questions :**

1. 🌶️${}^{\color{red}1.1}$ Assume the players win if *at least one* player correctly guesses the number on their own hat.  
Find a strategy that guarantees this victory.

2. 🌶️${}^{\color{red}1.9}$ Can we show that, if hats can take $k$ distinct values, there exists a strategy guaranteeing at least $\left\lfloor \frac{n}{k} \right\rfloor$ correct answers? Is this strategy optimal?

3. 🌶️${}^{\color{red}1.9}$ Consider now a variant of the game with $k=2$ (so each hat is labelled by a number in $\{0,1\}$). The $n$ players now stand in a line, one behind another: the first player sees the hats of the other $n-1$ players, the second player sees the hats of the $n-2$ players in front of him (but not the first player's hat, which is behind him), and so on, until the last player, who sees no hats at all. Starting with the first player, each player must announce aloud, one after another, the color that they believe their own hat has (thus, each subsequent player hears all the previous announcements, but not whether they were correct). What strategy can the players adopt to minimize, in the worst case, the number of players who guess incorrectly?

