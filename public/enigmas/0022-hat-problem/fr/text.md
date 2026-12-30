## Énoncé


Considérons le jeu suivant&nbsp;: $n$ joueurs affrontent le diable.  
Le diable place sur la tête de chaque joueur un chapeau portant un nombre entier compris entre $0$ et $n-1.$ Les nombres peuvent se répéter.  

Chaque joueur peut observer les chapeaux de tous les autres joueurs, à l’exception du sien, et aucune communication n’est permise.  

Avant le début du jeu, les joueurs peuvent s’accorder sur une stratégie commune. Ensuite, chaque joueur doit deviner en privé le numéro inscrit sur son propre chapeau.




**Questions :**

1. 🌶️${}^{\color{red}1.1}$ On suppose que les joueurs remportent le jeu si *au moins un* joueur devine correctement le numéro de son propre chapeau.  
Trouvez une stratégie permettant d'assurer cette victoire.

2. 🌶️${}^{\color{red}1.9}$ Peut-on montrer que, si les chapeaux peuvent prendre $k$ valeurs distinctes, il existe une stratégie garantissant au moins $\left\lfloor \frac{n}{k} \right\rfloor$ réponses correctes&nbsp;? Cette stratégie est-elle optimale&nbsp;? 

3. 🌶️${}^{\color{red}1.9}$ On considère à présent une variante du jeu, pour $k=2$ (les chapeaux portent donc un numéro dans $\{0,1\}$). Les $n$ joueurs sont désormais alignés les uns derrière les autres&nbsp;: le premier joueur voit les chapeaux des $n-1$ autres, le deuxième voit les chapeaux des $n-2$ joueurs qui le précèdent (mais pas celui du premier, situé derrière lui), et ainsi de suite jusqu'au dernier joueur, qui ne voit aucun chapeau. Dans cet ordre, en commençant par le premier joueur, chacun doit annoncer à voix haute, l'un après l'autre, la couleur qu'il pense porter sur son propre chapeau (les joueurs suivants entendent donc toutes les réponses données avant eux, mais pas si elles sont correctes ou non). Quelle stratégie les joueurs peuvent-ils adopter pour minimiser, dans le pire des cas, le nombre de joueurs qui se trompent&nbsp;?

