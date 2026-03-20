## Statement


You are all imprisoned in a perfect circular prison consisting of $n$ cells (you do not know $n$), all identical, isolated, and each containing exactly one prisoner.

Each cell contains a switch and a light bulb, but the wiring was clearly designed by a mad engineer.
At exactly noon, if the switch in a cell is in the "on" position, then the light in the next cell clockwise flashes briefly. Otherwise, the light remains off.

To prevent any communication, each night at midnight the guard anesthetizes everyone, resets all switches to "off", and randomly rearranges the prisoners (one per cell).

One day, the guard enters your cell and gives you a challenge. To gain freedom — for yourself and all others — there is only one rule:
at any time, any prisoner may shout: "We are $n$ prisoners!"
If correct: everyone is freed.
If wrong: everyone is executed.

The guard allows you to send a single written message to all other prisoners, in which you may explain the rules and propose a strategy. They cannot reply.
Naturally, the guard will carefully read your note... and then reshuffle the prisoners as much as needed to try to break your strategy.




**Questions :**

1. 🌶️${}^{\color{red}2.2}$ Assume prisoners can flip coins, allowing them to make random decisions that the guard cannot predict, even if he knows their strategy. Describe a strategy allowing the prisoners to determine $n$ (almost surely).

2. 🌶️${}^{\color{red}2.9}$ Give a deterministic solution that guarantees termination in a fixed number of days.

3. 🌶️${}^{\color{red}3.0}$ Now assume the prison is no longer circular, but is instead a strongly connected directed graph. Each cell contains at least one switch and one light, and each light is controlled by exactly one switch located in another cell. Describe a strategy allowing the prisoners to determine $n.$

