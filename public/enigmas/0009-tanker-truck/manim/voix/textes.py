"""
Ce que raconte le professeur dans la vidéo du camion-citerne, phrase par phrase,
dans les deux langues. Il est au volant.

`{nom}` marque un instant où il se passe quelque chose à l'image : la scène s'y
cale avec `self.cue("nom")`. `{nom+0.8}` ajoute en plus 0,8 s de silence juste
avant. Les deux langues ont les mêmes phrases et les mêmes repères.
"""
TEXTS = dict(
    fr=dict(
        bonjour="Bonjour, {enigme}voici une nouvelle énigme.",
        camion="Ce camion-citerne {mille}a une capacité de mille litres. {doit}Il doit transporter de l'essence {a}de la ville A "
               "{b}à la ville B, {distance}distantes de mille kilomètres.",
        consomme="Sa particularité : {roule}pour rouler, il consomme l'essence qu'il transporte, {litre}à raison d'un litre par kilomètre.",
        bidons="{bidons}Il peut aussi déposer des bidons d'essence {route}le long de la route, {autant}autant qu'il veut, "
               "{gros}aussi gros qu'il veut, {reprendre}et les récupérer plus tard.",
        q1="Première question. {depot}Le dépôt de la ville A contient trois mille litres. {max}Quelle quantité maximale d'essence "
           "{arrive}le camion peut-il amener en B ?",
        q2="Deuxième question. {q2}Quel stock minimal faut-il en A, {apporte}pour que le chauffeur puisse apporter mille litres "
           "d'essence en B ?",
        q3="Troisième question. {q3}Exprimez la quantité maximale d'essence que le camion peut amener en B, "
           "{fonction}en fonction du stock disponible en A.",
        fin="À vous de jouer !",
    ),
    en=dict(
        bonjour="Hello, {enigme}here is a new puzzle.",
        camion="This tanker truck {mille}has a capacity of a thousand liters. {doit}It must transport gasoline {a}from city A "
               "{b}to city B, {distance}which are a thousand kilometers apart.",
        consomme="Its special feature: {roule}in order to move, it consumes the fuel it is carrying, {litre}at a rate of one liter per kilometer.",
        bidons="{bidons}It may also drop fuel cans {route}along the road, {autant}as many as it likes, "
               "{gros}as large as it likes, {reprendre}and pick them up later.",
        q1="First question. {depot}The depot in city A contains three thousand liters. {max}What is the maximum amount of fuel "
           "{arrive}the truck can deliver to B?",
        q2="Second question. {q2}What is the minimum stock required in A, {apporte}for the driver to deliver a thousand liters "
           "of fuel to B?",
        q3="Third question. {q3}Express the maximum amount of fuel the truck can deliver to B, "
           "{fonction}as a function of the available stock in A.",
        fin="Your turn!",
    ),
)

# Ce que la voix doit lire autrement que ce qui est écrit
SPELLING = dict(
    fr={"ville B,": "ville Bé,", "en B ?": "en Bé ?", "en B,": "en Bé,"},
    en={},
)
