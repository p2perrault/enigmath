## Statement



The village of Quadrivillage is organized according to a grid of streets.  
At some intersections there is a house, for a total of $n$ houses in the village (each house shelters exactly one inhabitant).  
The mayor wishes to build a Grand Avenue: a road crossing the village in a straight line, in an oblique direction.  
His goal is to position this road so as to minimize the travel time of inhabitants to reach it.




**Questions :**

1. 🌶️${}^{\color{red}0.4}$ Assuming that inhabitants move only along the grid streets, determine, for a given Grand Avenue, the travel time of an inhabitant to reach it. 

2. 🌶️${}^{\color{red}2.1}$ Propose a quasi-quadratic time algorithm in $n$ that determines the optimal position of the Grand Avenue so as to minimize the sum of all inhabitants' travel times to it.

3. 🌶️${}^{\color{red}2.5}$ Before construction begins, several neighboring villages (also organized in a grid) wish to build their Grand Avenue under the same objective. However, according to local tradition, all these Grand Avenues must be parallel. The mayors therefore meet to jointly determine the optimal position of each Grand Avenue. If we consider $d$ villages and $n$ inhabitants per village, describe an $\mathcal O(dn^2\log(dn))$ algorithm to solve this minimization problem.

