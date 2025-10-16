## 1. What is a Field?

**Simple Definition:** A field is a set of numbers where you can add, subtract, multiply, and divide (except by 0) — and the results always stay inside that set.

**Think of it as:** A "perfect math playground" where you can do all basic arithmetic freely without leaving the playground.

### Field Requirements:
A set K with operations + and · is a field if:

1. **Closure**: a + b and a · b stay in K
2. **Associativity**: (a + b) + c = a + (b + c)
3. **Commutativity**: a + b = b + a
4. **Identity Elements**: 
   - 0 exists: a + 0 = a
   - 1 exists: a · 1 = a
5. **Inverses**:
   - Every a has -a: a + (-a) = 0
   - Every a≠0 has a⁻¹: a · a⁻¹ = 1
6. **Distributivity**: a · (b + c) = a·b + a·c

### Common Examples:

| Field | Elements | Description |
|-------|----------|-------------|
| ℝ | All real numbers | Normal arithmetic |
| ℚ | Fractions p/q | Rationals |
| 𝔽₅ | {0,1,2,3,4} | Integers mod 5 |

**Note:** Subtraction = adding the opposite (a - b = a + (-b))  
**Note:** Division = multiplying by inverse (a ÷ b = a · b⁻¹)

---

## 2. Prime Fields (𝔽ₚ)

**Simple Definition:** A field with p elements, where p is prime, using modular arithmetic.

**Notation:** 𝔽ₚ = ℤ/pℤ = {0, 1, 2, ..., p-1}

### Example: 𝔽₅
- Elements: {0, 1, 2, 3, 4}
- Addition: 3 + 4 = 7 ≡ 2 (mod 5)
- Multiplication: 2 × 3 = 6 ≡ 1 (mod 5)
- Every nonzero element has an inverse:

| a | Inverse a⁻¹ | Why |
|---|-------------|-----|
| 1 | 1 | 1×1=1 |
| 2 | 3 | 2×3≡1 |
| 3 | 2 | 3×2≡1 |
| 4 | 4 | 4×4≡1 |

**Why p must be prime:** Only then does every nonzero element have an inverse. If p is not prime (like 4 or 6), you get zero divisors (e.g., 2×3=0 mod 6).

---

## 3. Extension Fields (𝔽ₚⁿ)

**Simple Definition:** A bigger field with pⁿ elements, built using polynomials over 𝔽ₚ.

**Key Idea:** When n>1, we can't just use integers mod pⁿ (since pⁿ isn't prime). Instead, we use polynomials.

### Example: 𝔽₂₃ (8 elements)

**Building blocks:**
- Base field: 𝔽₂ = {0, 1}
- Choose irreducible polynomial: f(x) = x³ + x + 1
- Elements are polynomials of degree < 3:

```
{0, 1, x, x+1, x², x²+1, x²+x, x²+x+1}
```

**Operations:**
- Addition: Coefficient-wise mod 2 (XOR)
  - (x² + x) + (x + 1) = x² + 1
- Multiplication: Polynomial multiplication, then reduce by x³ = x + 1
  - x · (x + 1) = x² + x
  - x² · x = x³ ≡ x + 1 (mod f(x))

**Think of x as:** A symbolic generator where x³ = x + 1

**As vectors:** Each element a₀ + a₁x + a₂x² ↔ (a₀, a₁, a₂) where aᵢ ∈ {0,1}

---

## 4. Field Size Rules

**Critical Rule:** A field can exist with q elements **only if** q = pⁿ where p is prime and n ≥ 1.

| Size | Prime Power? | Field Exists? |
|------|--------------|---------------|
| 2 | 2¹ | ✅ |
| 4 | 2² | ✅ |
| 5 | 5¹ | ✅ |
| 6 | 2×3 | ❌ |
| 8 | 2³ | ✅ |
| 9 | 3² | ✅ |
| 10 | 2×5 | ❌ |

**Why 6 doesn't work:** In ℤ₆, you have 2×3=0 but neither is 0 (zero divisors) → not a field.

---

## 5. Vector Spaces

**Simple Definition:** A set of objects (vectors) you can add together and multiply by numbers (scalars), staying inside the same set.

**Formal:** V is a vector space over field K if:
- You can add vectors: u + v ∈ V
- You can scale vectors: λ·v ∈ V
- Addition and scaling follow natural rules

### Key Properties:
1. **Associativity**: u + (v + w) = (u + v) + w
2. **Commutativity**: u + v = v + u
3. **Zero vector**: v + 0 = v
4. **Additive inverse**: v + (-v) = 0
5. **Scalar associativity**: λ(μv) = (λμ)v
6. **Scalar identity**: 1·v = v
7. **Distributivity**: λ(u+v) = λu + λv

### Examples:

| Type | Field | Vectors | Example | Use |
|------|-------|---------|---------|-----|
| Geometric | ℝ | (x,y) | (2,3)+(1,4)=(3,7) | Physics |
| Binary | 𝔽₂ | (a,b,c), aᵢ∈{0,1} | (1,0,1)+(1,1,0)=(0,1,1) | Cryptography |
| Polynomial | ℝ | a+bx+cx² | (x²+2x)+(x²+3)=2x²+2x+3 | Signal processing |
| Function | ℝ | f:ℝ→ℝ | (f+g)(x)=f(x)+g(x) | Calculus |

**Note:** 𝔽₂₃ is both a field AND a 3D vector space over 𝔽₂.

---

## 6. Span

**Simple Definition:** All possible combinations you can make by scaling and adding a set of vectors.

**Formal:** Span(S) = {λ₁v₁ + λ₂v₂ + ... | λᵢ ∈ K, vᵢ ∈ S}

**Think of it as:** Everything you can "reach" using those vectors as building blocks.

### Example in ℝ³:
```
v₁ = (1,0,0)  — x-axis
v₂ = (0,1,0)  — y-axis  
v₃ = (0,0,1)  — z-axis

Span{v₁, v₂, v₃} = all of ℝ³
```

Any point (x,y,z) = x·v₁ + y·v₂ + z·v₃

**Visual:**
- 1 vector → spans a line
- 2 independent vectors → span a plane
- 3 independent vectors → span 3D space

---

## 7. Basis

**Simple Definition:** The smallest set of independent vectors that can build (span) the whole space.

**Requirements:**
1. **Linearly independent**: None can be made from others
2. **Spanning**: Together they reach the whole space

**Think of it as:** The minimal "toolkit" of building blocks.

### Example: Standard basis in ℝ³
```
B = {(1,0,0), (0,1,0), (0,0,1)}
```

✅ **Is a basis because:**
- Independent: none is a combination of others
- Spanning: any (x,y,z) = x(1,0,0) + y(0,1,0) + z(0,0,1)
- Minimal: remove any one → can't reach all of ℝ³

❌ **Not a basis:**
```
{(1,0,0), (0,1,0), (0,0,1), (1,1,0)}  — 4th is redundant
```

**Note:** In 𝔽₂₃, the basis is {1, x, x²} — three algebraic building blocks.

---

## 8. Change of Basis

**Simple Definition:** Converting vector coordinates from one basis to another using a matrix.

**The Idea:** Same vector, different coordinate system → different numbers.

### Formula:
Given bases B₁ and B₂, and change-of-basis matrix A:
```
y = Ax
```
- x = coordinates in B₁
- y = coordinates in B₂
- A = describes how to express B₁ using B₂

### Example:
```
B₁ = {(1,0), (1,1)}
B₂ = {(0,1), (1,0)}
A = [0 1]
    [1 1]

If x = (1,1) in B₁:
v = 1·(1,0) + 1·(1,1) = (2,1)  — actual vector

Then y = Ax = [0 1][1] = [1]
              [1 1][1]   [2]

Check: 1·(0,1) + 2·(1,0) = (2,1) ✓
```

**Analogy:** Like describing the same location using two different maps — coordinates change, location doesn't.

---

## 9. Linear Maps

**Simple Definition:** A function between vector spaces that preserves addition and scaling.

**Formal:** f: V → W is linear if:
1. **Additivity**: f(v₁ + v₂) = f(v₁) + f(v₂)
2. **Homogeneity**: f(λv) = λf(v)

**Think of it as:** Transformations that keep lines straight — no bending or warping.

### Matrix Representation:
Every linear map can be written as: **f(v) = Av**

### Examples:

| Type | Definition | Matrix | Effect |
|------|-----------|---------|--------|
| Projection | f(x,y) = x | [1 0] | Drop y-coordinate |
| Scaling | f(x,y) = (2x,3y) | [2 0; 0 3] | Stretch |
| Rotation | Rotate by θ | [cos θ -sin θ; sin θ cos θ] | Rotate |
| Reflection | f(x,y) = (x,-y) | [1 0; 0 -1] | Flip |
| Shear | f(x,y) = (x+y,y) | [1 1; 0 1] | Slant |

**Key Property:** Linear maps don't move the origin and keep straight lines straight.

---

## Quick Reference

### K × K → K means:
- Take 2 inputs from set K
- Output 1 result in K
- "Closure" — stay inside the same set

### 1, x, x² as basis:
- Not geometric directions (like î, ĵ, k̂)
- Algebraic building blocks
- Each element: a₀ + a₁x + a₂x² where aᵢ ∈ 𝔽ₚ

### Why cryptography uses fields:
- 𝔽ₚ: Used in RSA, ECC
- 𝔽₂ⁿ: Used in AES, error correction
- Modular arithmetic with guaranteed inverses
