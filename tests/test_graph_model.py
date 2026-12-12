"""Tests for graph_model.py. Run from the repository root:                                                       
    python -m tests.test_graph_model                                                                                 
    """                                                                                                              
                                                                                                                     
    from graph_model import (                                                                                        
        build_tournament_graph,                                                                                      
        build_weighted_edges,                                                                                        
        calculate_match_weights,                                                                                     
        normalize_transitions,                                                                                       
    )                                                                                                                
    from matches_parser import parse_matches                                                                         
                                                                                                                     
                                                                                                                     
    def check(condition, message):                                                                                   
        """Stops the tests with an error if the condition is False."""                                               
        if not condition:                                                                                            
            raise ValueError(f"TEST FAILED: {message}")                                                              
                                                                                                                     
                                                                                                                     
    def test_empty_matches():                                                                                        
        """Checks that empty matches produce an empty graph structure."""                                            
        graph = build_tournament_graph([])                                                                           
        check(graph["teams"] == [], "teams must be empty")                                                           
        check(graph["outgoing"] == {}, "outgoing must be empty")                                                     
        check(graph["transitions"] == {}, "transitions must be empty")                                               
        check(graph["dangling_nodes"] == [], "dangling_nodes must be empty")                                         
        check(graph["zero_win_nodes"] == [], "zero_win_nodes must be empty")                                         
        check(graph["components"] == [], "components must be empty")                                                 
        check(graph["is_disconnected"] is False, "empty graph is not disconnected")                                  
                                                                                                                     
                                                                                                                     
    def test_repeated_matches_sum_weights():                                                                         
        """Checks that repeated matches between the same teams accumulate weights."""                                
        matches = [("a", "b", 2, 0), ("a", "b", 1, 0)]                                                               
        edges = build_weighted_edges(matches, ["a", "b"], win_weight=1.0, goal_diff_factor=0.1)                      
        check(edges["b"]["a"] == 2.3, f"expected 2.3, got {edges['b']['a']}")                                        
        check(edges["a"] == {}, "winner must have no outgoing edges")                                                
                                                                                                                     
                                                                                                                     
    def test_transitions_sum_to_one():                                                                               
        """Checks that outgoing transition probabilities sum to 1.0 for non-dangling nodes."""                       
        matches = parse_matches("tests/data/upset.csv")                                                              
        graph = build_tournament_graph(matches)                                                                      
        for team, probs in graph["transitions"].items():                                                             
            if probs:                                                                                                
                total = sum(probs.values())                                                                          
                check(abs(total - 1.0) < 1e-9, f"{team} transition sum must be 1.0, got {total}")                    
                                                                                                                     
                                                                                                                     
    def test_simple_and_disconnected_datasets():                                                                     
        """Checks graph properties on simple.csv and disconnected.csv."""                                            
        simple_graph = build_tournament_graph(parse_matches("tests/data/simple.csv"))                                
        check(simple_graph["dangling_nodes"] == ["динамо"], "динамо must be dangling")                               
        check(simple_graph["zero_win_nodes"] == ["карпати"], "карпати must have zero incoming")                      
        check(simple_graph["is_disconnected"] is False, "simple.csv must be connected")                              
                                                                                                                     
        disc_graph = build_tournament_graph(parse_matches("tests/data/disconnected.csv"))                            
        check(disc_graph["is_disconnected"] is True, "disconnected.csv must be disconnected")                        
        check(                                                                                                       
            disc_graph["components"] == [["динамо", "шахтар"], ["зоря", "карпати"]],                                 
            f"unexpected components: {disc_graph['components']}",                                                    
        )                                                                                                            
                                                                                                                     
                                                                                                                     
    def test_invalid_inputs():                                                                                       
        """Checks that invalid scores or weights raise ValueError."""                                                
        for bad_call in [                                                                                            
            lambda: calculate_match_weights(-1, 0),                                                                  
            lambda: calculate_match_weights(1, 0, win_weight=-0.5),                                                  
            lambda: build_weighted_edges([("a", "a", 1, 0)], ["a"]),                                                 
            lambda: build_weighted_edges([("a", "b", 1, 0)], ["a"]),                                                 
        ]:                                                                                                           
            raised = False                                                                                           
            try:                                                                                                     
                bad_call()                                                                                           
            except ValueError:                                                                                       
                raised = True                                                                                        
            check(raised, "invalid input must raise ValueError")                                                     
                                                                                                                     
                                                                                                                     
    def test_normalize_dangling():                                                                                   
        """Checks that dangling nodes normalize to an empty dict."""                                                 
        probs = normalize_transitions({"a": {}, "b": {"a": 2.0, "c": 2.0}, "c": {}})                                 
        check(probs["a"] == {}, "dangling node must map to {}")                                                      
        check(probs["b"] == {"a": 0.5, "c": 0.5}, "probabilities must normalize to 0.5 each")                        
                                                                                                                     
                                                                                                                     
    if __name__ == "__main__":                                                                                       
        test_empty_matches()                                                                                         
        test_repeated_matches_sum_weights()                                                                          
        test_transitions_sum_to_one()                                                                                
        test_simple_and_disconnected_datasets()                                                                      
        test_invalid_inputs()                                                                                        
        test_normalize_dangling()                                                                                    
        print("All graph_model tests passed")
