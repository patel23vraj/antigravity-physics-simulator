# Mathematical Foundations

## 1. Newtonian Gravity

### Force Law
```
F_ij = -G * m_i * m_j / |r_ij|² * r_hat_ij

where:
  G = 6.67430 × 10^-11 m³/(kg·s²)
  r_ij = r_j - r_i (position vector from i to j)
  r_hat_ij = r_ij / |r_ij| (unit vector)
```

### Equations of Motion
```
m_i * d²r_i/dt² = Σ_j F_ij  (Newton's 2nd law)

For each body:
  a_i = Σ_{j≠i} G * m_j / |r_ij|² * r_hat_ij
```

### Potential Energy
```
U = -Σ_i Σ_{j>i} G * m_i * m_j / |r_ij|
```

### Total Energy
```
E = KE + PE
  = Σ_i (1/2) m_i v_i² - Σ_i Σ_{j>i} G * m_i * m_j / |r_ij|

Conservation: dE/dt = 0 (in isolated system)
```

### Angular Momentum
```
L = Σ_i m_i (r_i × v_i)

Conservation: dL/dt = 0 (no external torques)
```

## 2. Negative Mass Physics

### Bondi Analysis (1957)

**Case 1: Both masses positive**
```
m₁ > 0, m₂ > 0
F_12 = -G m₁ m₂ / r² r_hat  (attractive)
a_1 = -G m₂ / r² r_hat  (toward m₂)
a_2 = +G m₁ / r² r_hat  (toward m₁)
Result: Mutual attraction → orbits
```

**Case 2: Opposite sign masses** (THE WEIRD ONE)
```
m₁ > 0, m₂ = -|m₂| < 0

Force on m₁ from m₂:
F_12 = -G m₁ (-|m₂|) / r² r_hat = +G m₁ |m₂| / r² r_hat (repulsive)

Acceleration of m₁:
a_1 = F_12 / m₁ = +G |m₂| / r² r_hat (away from m₂)

Force on m₂ from m₁:
F_21 = -F_12 = -G m₁ |m₂| / r² r_hat (attractive toward m₁ in direction)

Acceleration of m₂:
a_2 = F_21 / m₂ = F_21 / (-|m₂|) = +G m₁ / r² r_hat (SAME DIRECTION as a_1!)

Result: RUNAWAY MOTION - both accelerate in same direction!
```

**Special Case: Equal magnitude masses**
```
m₁ = +m, m₂ = -m
|a_1| = |a_2| = G m / r²

If initially at rest, separation r remains constant!
Both accelerate at constant rate: a = G m / r²
Velocity grows linearly: v = (G m / r²) t
Energy: E = (1/2)m v² + (1/2)(-m)v² + G m² / r = G m² / r (constant > 0)
```

### Energy Conditions

**Weak Energy Condition (WEC):** ρ + P ≥ 0
- Violated by negative mass: ρ < 0

**Strong Energy Condition (SEC):** ρ + 3P ≥ 0
- Required for focusing of geodesics
- Violated by exotic matter in warp drives

**Null Energy Condition (NEC):** ρ + P ≥ 0
- Most fundamental
- Quantum fields can violate (Casimir effect)

## 3. Alcubierre Warp Drive

### Metric (in Cartesian coordinates)
```
ds² = -dt² + (dx - vₛ(t) f(rₛ) dt)² + dy² + dz²

where:
  vₛ(t) = ship velocity function (can exceed c)
  f(rₛ) = shape function (0 outside, 1 inside bubble)
  rₛ = sqrt[(x-xₛ(t))² + y² + z²]
  xₛ(t) = ship position
```

### Shape Function (Top-Hat Profile)
```
f(rₛ) = [tanh(σ(rₛ + R)) - tanh(σ(rₛ - R))] / [2 tanh(σR)]

Parameters:
  R = bubble radius
  σ = wall steepness (larger σ → thinner wall)

Properties:
  f(0) ≈ 1     (inside bubble)
  f(r>>R) ≈ 0  (outside bubble)
  df/dr is large at r ≈ R (bubble wall)
```

### Energy Density (Einstein Tensor)

```
G_{tt} = (8πG/c⁴) T_{tt}

For Alcubierre metric:
ρ = -c²/(8πG) * (vₛ² / c²) * (d²f/drₛ²) / (2r)

NEGATIVE at bubble wall where d²f/drₛ² > 0
```

### Total Exotic Matter Required
```
M_exotic = ∫ ρ dV ≈ -π R² σ (vₛ²/c²) / G

For vₛ = 10c, R = 100m, σ = 1/m:
M_exotic ≈ -10^64 kg ≈ 10^34 Jupiter masses!
```

### Proper vs Coordinate Velocity
```
Inside bubble (rₛ < R):
  Proper velocity: v_proper = dx_proper/dt_proper < c (always)
  Coordinate velocity: dx/dt = vₛ (can exceed c)

Outside bubble: normal spacetime, v < c
```

## 4. Gravitational Waves

### Linearized Einstein Equations
```
Metric: g_μν = η_μν + h_μν  where |h_μν| << 1

Wave equation:
  ∂²h_μν/∂t² - c²∇²h_μν = -16πG/c⁴ * T_μν
```

### Quadrupole Formula (Weak field)
```
h_ij(t,x) ≈ (2G/c⁴r) * d²I_ij/dt²

where I_ij = ∫ ρ(x) x_i x_j d³x (quadrupole moment)
```

### Strain from Binary System
```
h ≈ (4G²/c⁴) * (M²/r) * (v/c)²

For NS-NS merger at 100 Mpc:
  M ≈ 1.4 M_sun, v ≈ 0.3c, r = 100 Mpc
  h ≈ 10^-21 (detectable by LIGO!)
```

### Energy Radiated (Quadrupole)
```
dE/dt = -(G/5c⁵) * d³I_ij/dt³ * d³I_ij/dt³

For circular binary:
  P = (32/5) * (G⁴/c⁵) * (m₁ m₂)² (m₁+m₂) / r⁵
```

## 5. Numerical Integration

### Phase Space
```
State: z = (r₁, r₂, ..., r_N, v₁, v₂, ..., v_N)  ∈ R^(6N)

Evolution: dz/dt = f(z)
where f(z) = (v₁, v₂, ..., v_N, a₁(r), a₂(r), ..., a_N(r))
```

### Symplectic Structure
```
Hamiltonian: H(q, p) = Σ p_i²/(2m_i) + U(q)

Hamilton's equations:
  dq_i/dt = ∂H/∂p_i = p_i/m_i
  dp_i/dt = -∂H/∂q_i = -∂U/∂q_i

Symplectic integrator preserves: ∇_q × ∇_p H
```

### Verlet (Symplectic)
```
r(t+Δt) = r(t) + v(t)Δt + (1/2)a(t)Δt²
v(t+Δt) = v(t) + (1/2)[a(t) + a(t+Δt)]Δt

Error per step: O(Δt³)
Energy drift: Bounded (oscillates, doesn't grow)
```

### RK4 (Non-Symplectic)
```
k₁ = f(t, z)
k₂ = f(t + Δt/2, z + Δt*k₁/2)
k₃ = f(t + Δt/2, z + Δt*k₂/2)
k₄ = f(t + Δt, z + Δt*k₃)

z(t+Δt) = z(t) + Δt*(k₁ + 2k₂ + 2k₃ + k₄)/6

Error per step: O(Δt⁵)
Energy drift: O(Δt⁴) * t (grows linearly!)
```

### Stability Analysis
```
For oscillator: d²x/dt² = -ω²x

Stability condition:
  Euler:    Δt < 2/ω  (unstable for large Δt)
  RK4:      Δt < 2.8/ω
  Verlet:   Unconditionally stable (bounded error)
```

## 6. Conservation Laws

### Energy
```
dE/dt = Σ_i m_i v_i · a_i + Σ_i Σ_{j>i} G m_i m_j / r_ij² * (v_i - v_j) · r_hat_ij
      = 0 (for conservative forces)

Numerical check:
  η_E = |E(t) - E(0)| / |E(0)| < tolerance
```

### Momentum
```
P = Σ_i m_i v_i

dP/dt = Σ_i F_i^ext  (only external forces change P)

For isolated system: P = const
```

### Angular Momentum
```
L = Σ_i r_i × (m_i v_i)

dL/dt = Σ_i r_i × F_i^ext = τ^ext

For central forces: dL/dt = 0
```

### Virial Theorem (Time-Averaged)
```
2<KE> + <PE> = 0  (for bound system in equilibrium)

Virial ratio: η = -PE / (2*KE)
  η = 1: equilibrium
  η < 1: expanding
  η > 1: collapsing
```