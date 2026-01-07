# rl/q_learning.py

import random
import pickle

class QLearningAgent:
    def __init__(self, actions, alpha=0.1, gamma=0.9, epsilon=0.2):
        self.actions = actions
        self.alpha = alpha      
        self.gamma = gamma      
        self.epsilon = epsilon  
        self.q_table = dict()

    #  Q-value
    def get_q(self, state, action):
        return self.q_table.get(state, {}).get(action, 0.0)

    # decide action 
    def choose_action(self, state):
        if random.random() < self.epsilon:
            return random.choice(self.actions)
        
        q_values = {a: self.get_q(state, a) for a in self.actions}
        max_q = max(q_values.values())
        best_actions = [a for a, q in q_values.items() if q == max_q]
        return random.choice(best_actions)

    # Update Q-table
    def learn(self, state, action, reward, next_state):
        old_q = self.get_q(state, action)
        next_max = max([self.get_q(next_state, a) for a in self.actions])
        new_q = old_q + self.alpha * (reward + self.gamma * next_max - old_q)

        if state not in self.q_table:
            self.q_table[state] = dict()
        self.q_table[state][action] = new_q

    # Save & load q table
    def save_q_table(self, filepath):
        with open(filepath, "wb") as f:
            pickle.dump(self.q_table, f)

    def load_q_table(self, filepath):
        with open(filepath, "rb") as f:
            self.q_table = pickle.load(f)
