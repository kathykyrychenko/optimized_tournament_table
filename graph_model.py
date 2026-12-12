"""Графова модель турніру: побудова вершин, зважених ребер та аналіз особливих випадків."""                      
                                                                                                                     
                                                                                                                     
    def collect_teams(matches: list) -> list:                                                                        
        """Збирає відсортований список унікальних назв команд зі списку матчів.                                      
                                                                                                                     
        >>> collect_teams([("динамо", "шахтар", 2, 0), ("шахтар", "динамо", 1, 1)])                                  
        ['динамо', 'шахтар']                                                                                         
        """                                                                                                          
        teams_set = set()                                                                                            
        for team1, team2, _, _ in matches:                                                                           
            teams_set.add(team1)                                                                                     
            teams_set.add(team2)                                                                                     
        return sorted(teams_set)                                                                                     
                                                                                                                     
                                                                                                                     
    def calculate_match_weights(                                                                                     
        score1: int,                                                                                                 
        score2: int,                                                                                                 
        win_weight: float = 1.0,                                                                                     
        draw_weight: float = 0.5,                                                                                    
        goal_diff_factor: float = 0.1,                                                                               
    ) -> tuple:                                                                                                      
        """Обчислює напрямок і вагу передачі рейтингу за результат одного матчу.                                     
                                                                                                                     
        Повертає кортеж (weight_1_to_2, weight_2_to_1):                                                              
        - якщо переміг team1: вага йде від team2 до team1 (0.0, w);                                                  
        - якщо переміг team2: вага йде від team1 до team2 (w, 0.0);                                                  
        - якщо нічия: обидві команди передають по draw_weight одна одній.                                            
                                                                                                                     
        >>> calculate_match_weights(2, 0, goal_diff_factor=0.1)                                                      
        (0.0, 1.2)                                                                                                   
        >>> calculate_match_weights(1, 3, goal_diff_factor=0.0)                                                      
        (1.0, 0.0)                                                                                                   
        >>> calculate_match_weights(1, 1)                                                                            
        (0.5, 0.5)                                                                                                   
        """                                                                                                          
        if score1 < 0 or score2 < 0:                                                                                 
            raise ValueError("Match scores must be non-negative")                                                    
        if win_weight < 0 or draw_weight < 0 or goal_diff_factor < 0:                                                
            raise ValueError("Weights and goal_diff_factor must be non-negative")                                    
                                                                                                                     
        diff = abs(score1 - score2)                                                                                  
                                                                                                                     
        if score1 > score2:                                                                                          
            weight = win_weight + goal_diff_factor * diff                                                            
            return 0.0, round(weight, 6)                                                                             
                                                                                                                     
        if score2 > score1:                                                                                          
            weight = win_weight + goal_diff_factor * diff                                                            
            return round(weight, 6), 0.0                                                                             
                                                                                                                     
        return round(draw_weight, 6), round(draw_weight, 6)                                                          
                                                                                                                     
                                                                                                                     
    def build_weighted_edges(                                                                                        
        matches: list,                                                                                               
        teams: list,                                                                                                 
        win_weight: float = 1.0,                                                                                     
        draw_weight: float = 0.5,                                                                                    
        goal_diff_factor: float = 0.1,                                                                               
    ) -> dict:                                                                                                       
        """Будує словник вихідних зважених ребер outgoing[src][dst] = weight.                                        
                                                                                                                     
        Повторні матчі між тими самими командами сумують відповідні ваги.                                            
                                                                                                                     
        >>> edges = build_weighted_edges([("a", "b", 2, 0)], ["a", "b"], goal_diff_factor=0.0)                       
        >>> edges["b"]["a"]                                                                                          
        1.0                                                                                                          
        >>> edges["a"]                                                                                               
        {}                                                                                                           
        """                                                                                                          
        outgoing = {team: {} for team in teams}                                                                      
                                                                                                                     
        for team1, team2, score1, score2 in matches:                                                                 
            if team1 not in outgoing or team2 not in outgoing:                                                       
                raise ValueError(f"Unknown team in match: ({team1}, {team2})")                                       
            if team1 == team2:                                                                                       
                raise ValueError(f"A team cannot play against itself: {team1}")                                      
                                                                                                                     
            w_1_to_2, w_2_to_1 = calculate_match_weights(                                                            
                score1,                                                                                              
                score2,                                                                                              
                win_weight=win_weight,                                                                               
                draw_weight=draw_weight,                                                                             
                goal_diff_factor=goal_diff_factor,                                                                   
            )                                                                                                        
                                                                                                                     
            if w_1_to_2 > 0.0:                                                                                       
                outgoing[team1][team2] = round(                                                                      
                    outgoing[team1].get(team2, 0.0) + w_1_to_2, 6                                                    
                )                                                                                                    
            if w_2_to_1 > 0.0:                                                                                       
                outgoing[team2][team1] = round(                                                                      
                    outgoing[team2].get(team1, 0.0) + w_2_to_1, 6                                                    
                )                                                                                                    
                                                                                                                     
        return outgoing                                                                                              
                                                                                                                     
                                                                                                                     
    def normalize_transitions(outgoing: dict) -> dict:                                                               
        """Нормалізує вихідні ваги кожної вершини у ймовірності переходу (сума = 1.0).                               
                                                                                                                     
        Для висячих вершин (без вихідних ребер) словник переходів залишається порожнім.                              
                                                                                                                     
        >>> probs = normalize_transitions({"a": {}, "b": {"a": 1.0, "c": 3.0}, "c": {}})                             
        >>> probs["b"]                                                                                               
        {'a': 0.25, 'c': 0.75}                                                                                       
        >>> probs["a"]                                                                                               
        {}                                                                                                           
        """                                                                                                          
        transitions = {}                                                                                             
        for src, targets in outgoing.items():                                                                        
            total = sum(targets.values())                                                                            
            if total > 0.0:                                                                                          
                transitions[src] = {dst: weight / total for dst, weight in targets.items()}                          
            else:                                                                                                    
                transitions[src] = {}                                                                                
        return transitions                                                                                           
                                                                                                                     
                                                                                                                     
    def find_dangling_nodes(outgoing: dict) -> list:                                                                 
        """Знаходить вершини без вихідних зв'язків (команди без поразок і нічиїх).                                   
                                                                                                                     
        >>> find_dangling_nodes({"динамо": {}, "шахтар": {"динамо": 1.0}})                                           
        ['динамо']                                                                                                   
        """                                                                                                          
        return sorted(                                                                                               
            team for team, targets in outgoing.items() if sum(targets.values()) == 0.0                               
        )                                                                                                            
                                                                                                                     
                                                                                                                     
    def find_zero_in_degree_nodes(outgoing: dict) -> list:                                                           
        """Знаходить вершини без вхідних зв'язків (команди без перемог і нічиїх).                                    
                                                                                                                     
        >>> find_zero_in_degree_nodes({"динамо": {}, "карпати": {"динамо": 1.0}})                                    
        ['карпати']                                                                                                  
        """                                                                                                          
        has_incoming = {team: False for team in outgoing}                                                            
        for targets in outgoing.values():                                                                            
            for dst, weight in targets.items():                                                                      
                if weight > 0.0:                                                                                     
                    has_incoming[dst] = True                                                                         
                                                                                                                     
        return sorted(team for team, incoming in has_incoming.items() if not incoming)                               
                                                                                                                     
                                                                                                                     
    def find_connected_components(teams: list, matches: list) -> list:                                               
        """Знаходить слабко зв'язані компоненти графа турніру (ізольовані групи команд).                             
                                                                                                                     
        >>> comps = find_connected_components(                                                                       
        ...     ["a", "b", "c", "d"], [("a", "b", 1, 0), ("c", "d", 2, 1)]                                           
        ... )                                                                                                        
        >>> comps                                                                                                    
        [['a', 'b'], ['c', 'd']]                                                                                     
        """                                                                                                          
        undirected = {team: set() for team in teams}                                                                 
        for team1, team2, _, _ in matches:                                                                           
            if team1 not in undirected or team2 not in undirected:                                                   
                raise ValueError(f"Unknown team in match: ({team1}, {team2})")                                       
            undirected[team1].add(team2)                                                                             
            undirected[team2].add(team1)                                                                             
                                                                                                                     
        visited = set()                                                                                              
        components = []                                                                                              
                                                                                                                     
        for team in sorted(teams):                                                                                   
            if team in visited:                                                                                      
                continue                                                                                             
                                                                                                                     
            component = []                                                                                           
            stack = [team]                                                                                           
            visited.add(team)                                                                                        
                                                                                                                     
            while stack:                                                                                             
                curr = stack.pop()                                                                                   
                component.append(curr)                                                                               
                for neighbor in sorted(undirected[curr]):                                                            
                    if neighbor not in visited:                                                                      
                        visited.add(neighbor)                                                                        
                        stack.append(neighbor)                                                                       
                                                                                                                     
            components.append(sorted(component))                                                                     
                                                                                                                     
        return components                                                                                            
                                                                                                                     
                                                                                                                     
    def build_tournament_graph(                                                                                      
        matches: list,                                                                                               
        win_weight: float = 1.0,                                                                                     
        draw_weight: float = 0.5,                                                                                    
        goal_diff_factor: float = 0.1,                                                                               
    ) -> dict:                                                                                                       
        """Будує повну графову модель турніру зі списку матчів.                                                      
                                                                                                                     
        Повертає словник із ключами:                                                                                 
        - 'teams': відсортований список вершин (команд);                                                             
        - 'outgoing': сирі накопичені ваги ребер outgoing[from][to];                                                 
        - 'transitions': нормалізовані ймовірності переходів transitions[from][to];                                  
        - 'dangling_nodes': вершини без вихідних ребер (непереможні);                                                
        - 'zero_win_nodes': вершини без вхідних ребер (без перемог/нічиїх);                                          
        - 'components': список компонент зв'язності графа;                                                           
        - 'is_disconnected': True, якщо турнір розбитий на кілька незв'язаних груп.                                  
                                                                                                                     
        >>> simple = [                                                                                               
        ...     ("динамо", "шахтар", 2, 0),                                                                          
        ...     ("динамо", "карпати", 3, 1),                                                                         
        ...     ("динамо", "зоря", 1, 0),                                                                            
        ...     ("шахтар", "карпати", 2, 1),                                                                         
        ...     ("шахтар", "зоря", 1, 0),                                                                            
        ...     ("карпати", "зоря", 0, 2),                                                                           
        ... ]                                                                                                        
        >>> graph = build_tournament_graph(simple, goal_diff_factor=0.0)                                             
        >>> graph["teams"]                                                                                           
        ['динамо', 'зоря', 'карпати', 'шахтар']                                                                      
        >>> graph["dangling_nodes"]                                                                                  
        ['динамо']                                                                                                   
        >>> graph["zero_win_nodes"]                                                                                  
        ['карпати']                                                                                                  
        >>> graph["is_disconnected"]                                                                                 
        False                                                                                                        
        """                                                                                                          
        if not matches:                                                                                              
            return {                                                                                                 
                "teams": [],                                                                                         
                "outgoing": {},                                                                                      
                "transitions": {},                                                                                   
                "dangling_nodes": [],                                                                                
                "zero_win_nodes": [],                                                                                
                "components": [],                                                                                    
                "is_disconnected": False,                                                                            
            }                                                                                                        
                                                                                                                     
        teams = collect_teams(matches)                                                                               
        outgoing = build_weighted_edges(                                                                             
            matches,                                                                                                 
            teams,                                                                                                   
            win_weight=win_weight,                                                                                   
            draw_weight=draw_weight,                                                                                 
            goal_diff_factor=goal_diff_factor,                                                                       
        )                                                                                                            
        transitions = normalize_transitions(outgoing)                                                                
        dangling_nodes = find_dangling_nodes(outgoing)                                                               
        zero_win_nodes = find_zero_in_degree_nodes(outgoing)                                                         
        components = find_connected_components(teams, matches)                                                       
                                                                                                                     
        return {                                                                                                     
            "teams": teams,                                                                                          
            "outgoing": outgoing,                                                                                    
            "transitions": transitions,                                                                              
            "dangling_nodes": dangling_nodes,                                                                        
            "zero_win_nodes": zero_win_nodes,                                                                        
            "components": components,                                                                                
            "is_disconnected": len(components) > 1,                                                                  
        }                                                                                                            
                                                                                                                     
                                                                                                                     
    if __name__ == "__main__":                                                                                       
        import doctest                                                                                               
                                                                                                                     
        doctest.testmod()                                                                                            
                                                                                                                     
        simple_matches = [                                                                                           
            ("динамо", "шахтар", 2, 0),                                                                              
            ("динамо", "карпати", 3, 1),                                                                             
            ("динамо", "зоря", 1, 0),                                                                                
            ("шахтар", "карпати", 2, 1),                                                                             
            ("шахтар", "зоря", 1, 0),                                                                                
            ("карпати", "зоря", 0, 2),                                                                               
        ]                                                                                                            
                                                                                                                     
        tournament_graph = build_tournament_graph(simple_matches)                                                    
        print("Команди:", tournament_graph["teams"])                                                                 
        print("Висячі вершини (без поразок):", tournament_graph["dangling_nodes"])                                   
        print("Без вхідних ребер (без перемог):", tournament_graph["zero_win_nodes"])                                
        print("Розбитий граф:", tournament_graph["is_disconnected"])                                                 
        print("Вихідні ваги:")                                                                                       
        for src, edges in tournament_graph["outgoing"].items():                                                      
            print(f"  {src} -> {edges}")   
