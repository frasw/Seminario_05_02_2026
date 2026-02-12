## Exam Solution - Counting Strategy
#
# Methodology:
# I model the problem using Constraint Programming with Z3 Optimizer.
# The game is represented as a linear sequence of states (Accumulator model).
# - An initial number is chosen.
# - Up to 5 subsequent operations (steps) can be applied.
# - Each step combines the current accumulator with a new number from the hand.
# - An "operation" variable decides the type (+, -, *, /, or SKIP).
# - "SKIP" allows the solver to stop early, effectively using fewer numbers.
#
# Optimization goals:
# 1. Minimize distance from goal (primary).
# 2. Minimize number of active steps (secondary, for elegance).

from z3 import *
import random

def abs_z3(x):
    """Returns absolute value in Z3 logic."""
    return If(x >= 0, x, -x)

def CountingStrategy(numbers, goal):
    print(f"Solving for inputs: {numbers} -> Target: {goal}")
    
    s = Optimize()
    
    # --- 1. CONFIGURATION ---
    MAX_STEPS = 5
    # Operations map: 0:+, 1:-, 2:*, 3:/, 4:SKIP
    
    # --- 2. VARIABLES ---
    
    # Index of the initial number selected from the hand (0-5)
    initial_idx = Int('initial_idx')
    s.add(initial_idx >= 0, initial_idx < 6)
    
    # The value corresponding to that index
    initial_val = Int('initial_val')
    for i in range(6):
        s.add(Implies(initial_idx == i, initial_val == numbers[i]))
        
    # Accumulators: acc[k] is the result after step k-1
    acc = [Int(f'acc_{k}') for k in range(MAX_STEPS + 1)]
    s.add(acc[0] == initial_val)
    
    # Variables for each step
    steps = []
    for k in range(MAX_STEPS):
        steps.append({
            'op':   Int(f'step_{k}_op'),   # 0..4
            'oidx': Int(f'step_{k}_oidx'), # Index of operand from hand (0..5)
            'oval': Int(f'step_{k}_oval'), # Value of operand
            'res':  acc[k+1]               # Result of this step
        })

    # --- 3. CONSTRAINTS ---

    # A. Usage Constraints (Each number used max once)
    for i in range(6):
        # A number is used if it's the initial selection...
        used_as_init = If(initial_idx == i, 1, 0)
        
        # ...or if it's used as an operand in a non-SKIP step.
        used_in_steps = Sum([
            If(And(st['op'] != 4, st['oidx'] == i), 1, 0) 
            for st in steps
        ])
        s.add(used_as_init + used_in_steps <= 1)

    # B. Step Logic
    for k in range(MAX_STEPS):
        st = steps[k]
        prev_val = acc[k]
        next_val = acc[k+1]
        
        # 1. Operand Setup
        s.add(st['oidx'] >= 0, st['oidx'] < 6)
        # Map operand index to value
        for i in range(6):
            s.add(Implies(st['oidx'] == i, st['oval'] == numbers[i]))
            
        # 2. Operation Domain
        s.add(st['op'] >= 0, st['op'] <= 4)
        
        # 3. Arithmetic Logic
        s.add(Implies(st['op'] == 0, next_val == prev_val + st['oval'])) # Add
        s.add(Implies(st['op'] == 1, next_val == prev_val - st['oval'])) # Sub
        s.add(Implies(st['op'] == 2, next_val == prev_val * st['oval'])) # Mul
        
        # Div: Must be exact (remainder 0) and non-zero denominator
        s.add(Implies(st['op'] == 3, And(
            st['oval'] != 0, 
            prev_val % st['oval'] == 0,
            next_val == prev_val / st['oval']
        )))
        
        # SKIP: Keep value unchanged
        s.add(Implies(st['op'] == 4, next_val == prev_val))
        
        # 4. SKIP Ordering: If a step is SKIP, all following steps must be SKIP
        if k > 0:
            s.add(Implies(steps[k-1]['op'] == 4, st['op'] == 4))

    # --- 4. OPTIMIZATION OBJECTIVES ---
    
    dist = Int('dist')
    final_val = acc[MAX_STEPS]
    s.add(dist == abs_z3(final_val - goal))
    
    # Count real operations (non-SKIP)
    real_ops_count = Sum([If(st['op'] != 4, 1, 0) for st in steps])
    
    # Priority 1: Minimize distance to goal
    s.minimize(dist)
    
    # Priority 2: Minimize number of operations
    s.minimize(real_ops_count)

    # --- 5. EXECUTION ---
    print("Solver running...")
    if s.check() == sat:
        m = s.model()
        
        final_v = m[final_val].as_long()
        d_val = m[dist].as_long()
        init_v = m[initial_val].as_long()
        
        print("\n" + "="*40)
        print("WINNING STRATEGY FOUND")
        print("="*40)
        print(f"Initial number: {init_v}")
        
        op_map = {0: '+', 1: '-', 2: '*', 3: '/'}
        step_count = 1
        curr = init_v
        
        for k in range(MAX_STEPS):
            op_id = m[steps[k]['op']].as_long()
            
            # Stop if SKIP
            if op_id == 4:
                break
                
            op_char = op_map[op_id]
            oval = m[steps[k]['oval']].as_long()
            
            # Recalculate result in Python for display safety
            if op_id == 0: res = curr + oval
            elif op_id == 1: res = curr - oval
            elif op_id == 2: res = curr * oval
            elif op_id == 3: res = int(curr / oval)
            
            print(f"Step {step_count}: operation {op_char} with number {oval} -> result {res}")
            
            curr = res
            step_count += 1
            
        print("-" * 20)
        print(f"Final number: {final_v}")
        print(f"Distance from goal: {d_val}")
    else:
        print("No solution found (Unexpected).")

# --- MAIN ---
if __name__ == "__main__":
    
    # Random Test Case
    DIM = 6
    RANGE = 100
    X = random.sample(range(1, RANGE), DIM)
    goal = random.randint(0, 1000)

    CountingStrategy(X, goal)