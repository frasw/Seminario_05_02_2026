# Counting Game Solver using Z3

## Overview
This project implements an automated solver for the "Counting Game" arithmetic puzzle. The objective is to combine six input integers using elementary arithmetic operations (`+`, `-`, `*`, `/`) to reach—or approach as closely as possible—a specific target goal number.

The solution utilizes the **Z3 Theorem Prover** (specifically the `z3.Optimize` module) to model the game constraints mathematically and find the optimal winning strategy without relying on brute-force recursion.

## Methodology
The problem is modeled using **Constraint Programming (CP)**. The game flow is represented as a linear state machine, often referred to as an "Accumulator Model."

### 1. Linear Sequence Model
Instead of building a complex expression tree, the solver models the game as a sequential process:
* The solver selects an **initial number** from the pool of six inputs.
* It then performs a sequence of up to **5 steps**.
* In each step, an operation is applied between the current accumulated value and a new number chosen from the remaining pool.

### 2. The "SKIP" Operation
To allow for elegant solutions that do not require all six numbers, a special **SKIP** operation is introduced into the model's domain.
* If the solver selects `SKIP` for a specific step, the accumulator value remains unchanged.
* This effectively ignores that step, allowing the solver to "stop early" once the goal is reached.

### 3. Optimization Strategy
The solver employs a hierarchical (lexicographic) optimization strategy:
1.  **Priority 1:** Minimize the absolute distance to the goal (finding an exact match whenever possible).
2.  **Priority 2:** Minimize the count of non-SKIP operations (preferring concise solutions that use fewer input numbers).

## Game Rules & Constraints
* **Operations:** Addition, Subtraction, Multiplication, and Division.
* **Division Constraint:** Division is only permitted if the result is an integer (no remainder) and the denominator is non-zero.
* **Number Usage:** Each of the six input numbers may be used at most once.
* **Goal:** If the exact target cannot be reached, the solution provides the mathematically closest reachable number.

## Requirements
* Python 3.x
* `z3-solver` library

## Usage
To run the solver, simply execute the script. The `main` block generates a random set of 6 numbers and a random goal.

```bash
python Exam.py
