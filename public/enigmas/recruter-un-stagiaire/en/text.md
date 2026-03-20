## Statement



To recruit an intern, a company conducts individual interviews with a few students from a university, one by one. During each interview, the student presents their transcript, indicating their annual average grade (a score in $[0,1]$).  
After each interview, the company must immediately make a decision: accept the student as an intern (and stop the process) or reject them permanently and move on to the next candidate.  
In reality, the company, rather careless, only looks at the score to make its decision.

The list of interviews contains $n \geq 2$ rounds (the company knows the value of $n$). For each round, the student is randomly selected (with replacement) from all students in the university (meaning the same student may appear multiple times).




**Questions :**

1. 🌶️${}^{\color{red}1.6}$💻${}^{\color{blue}0.9}$ Can we design a strategy that guarantees the company will recruit, with probability at least $1/e,$ the student with the best score among the $n$?

2. 🌶️${}^{\color{red}1.0}$ The company has consulted past records and now knows the score distribution of students at the university.  
Moreover, the university has followed a special protocol when generating the interview list, designed to avoid selecting an excellent candidate too early at the expense of intermediate profiles: the student at position $i$ is drawn uniformly from those whose score lies in the interval $[a_i, b_i],$ where $(a_i)$ is decreasing and $(b_i)$ is increasing. These sequences are known to the company.  
Show that the company can adopt a strategy such that the expected score of the selected student is at least half the expected score of the best among the $n$ students. Can we do better?

3. 🌶️${}^{\color{red}2.2}$ Suppose the company can now freely reorder the sequence of interviews before they begin. Applying the optimal strategy afterward, what order should be chosen to maximize the expected score of the selected student?

