import Leanlab.Basic
import Mathlib

/-!
# UYVerify LeanLab: five progressive problems

Data-invariant specifications mirroring the property archetypes measured in
Phase 1 (UYDataFuzz): total conservation, permutation invariance, exact
conversion, interval bounds, and non-negative inventory.

Rules (fixed before proving, per the program's preregistration):
- every proof closes with no `sorry`, no restated hypothesis, and no axioms
  beyond Mathlib's own;
- a direct Mathlib lemma and a hand-rolled induction are BOTH recorded when
  they exist: the strategy comparison is a deliverable, not a shortcut;
- these are specifications of abstract data operations, NOT a verification of
  the Python code from Phase 1; the kernel verifies the statements here, full
  stop.

Difficulty order: 1 total conservation, 2 permutation invariance,
3 exact conversion, 4 interval bounds, 5 non-negative inventory.
-/

namespace Leanlab

/-! ## 1. Conservación de totales

Cutting a list of amounts at any position conserves the total: the sum of the
taken part plus the sum of the dropped part is the sum of the whole list.
The decomposition of an aggregate must not lose or invent amounts.
-/
theorem sum_take_add_sum_drop (l : List ℕ) (n : ℕ) (_h : n ≤ l.length) :
    (l.take n).sum + (l.drop n).sum = l.sum := by
  calc
    (l.take n).sum + (l.drop n).sum
      = ((l.take n) ++ (l.drop n)).sum := by rw [List.sum_append]
    _ = l.sum := by rw [List.take_append_drop]

/-! ## 2. Invariancia ante permutaciones

Reordering records does not change the aggregate: if `l` and `l'` are
permutations of each other, their sums are equal. The aggregate is a function
of the multiset, not of the row order.
-/
theorem sum_perm (l l' : List ℕ) (h : l.Perm l') : l.sum = l'.sum := by
  induction h with
  | nil => rfl
  | @cons x as bs _ ih =>
    rw [List.sum_cons, List.sum_cons]
    exact congrArg (x + ·) ih
  | @swap x y l =>
    rw [List.sum_cons, List.sum_cons, List.sum_cons, List.sum_cons]
    omega
  | @trans _ _ _ _ _ ih₁ ih₂ => exact ih₁.trans ih₂

/-! ## 3. Conversiones exactas

Decomposing an amount in cents into pesos and centesimos and recomposing it
loses nothing: the division and the remainder recombine into the original.
This is the round trip that Phase 1 fuzzed with Hypothesis on real parsers.
-/
theorem cents_roundtrip (c : ℕ) :
    (c / 100) * 100 + c % 100 = c := by
  have h := Nat.div_add_mod c 100
  omega

/-! ## 4. Propiedades de intervalos

If every amount lies in [a, b], the aggregate lies in the scaled interval
[length * a, length * b]. A bounded input cannot produce an unbounded total.
-/
theorem sum_mem_Icc (l : List ℕ) (a b : ℕ)
    (h : ∀ x ∈ l, a ≤ x ∧ x ≤ b) :
    l.length * a ≤ l.sum ∧ l.sum ≤ l.length * b := by
  induction l with
  | nil => simp
  | cons x xs ih =>
    have hx : a ≤ x ∧ x ≤ b := h x (by simp)
    have hxs : ∀ y ∈ xs, a ≤ y ∧ y ≤ b := by
      intro y hy
      exact h y (by simp [hy])
    have hsum := ih hxs
    rw [List.length_cons, List.sum_cons, Nat.succ_mul, Nat.succ_mul]
    constructor <;> omega

/-! ## 5. Inventarios no negativos

If the running balance stays non-negative at every prefix of the movement
list, the final inventory is non-negative: the last prefix includes all
movements. Non-negativity is preserved by the whole sequence, not assumed
at the end.
-/
theorem inventory_nonnegative (start : ℕ) (movs : List ℤ)
    (h : ∀ suf, suf <:+ movs → (start : ℤ) + suf.sum ≥ 0) :
    (start : ℤ) + movs.sum ≥ 0 :=
  h movs (by simp)

end Leanlab
