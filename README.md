# Antigravity Physics Simulator

A comprehensive physics simulation package for exotic gravitational phenomena including negative mass interactions, warp drive mechanics, and gravitational waves.

## Quick Start

```bash
# Interactive simulation
python src/interactive/pygame_sim.py

# Run pre-configured scenario
python scripts/run_experiments.py --scenario negative_mass_runaway

# Launch web viewer
python src/interactive/web_viewer.py
```

## Physics Overview

### Newtonian Gravity
```
F = -G * m1 * m2 / r² * r_hat
Potential: U = -G * m1 * m2 / r
Escape velocity: v_esc = sqrt(2*G*M/r)
```

### Negative Mass Physics

Three interaction types:

1. **Positive + Positive (normal):**
   Both attract → standard orbits

2. **Positive + Negative (exotic):**
   - Force on +m: F = +G*m*|m_neg|/r² (repulsive)
   - Force on -m: F = -G*m*|m_neg|/r² (attractive direction)
   - But a = F/m, so -m accelerates opposite to F
   - Result: BOTH accelerate in SAME direction → runaway motion!
   
   Energy: E = (1/2)mv₁² + (1/2)(-m)v₂² + G*m*|m|/r
   Can be negative while kinetic terms positive (exotic)

3. **Negative + Negative:**
   Both attract (force calculation same as normal)
   But F = ma with negative m → opposite acceleration
   Net: still attract and can orbit

### Alcubierre Warp Drive
```
Metric: ds² = -dt² + (dx - vₛ f(rₛ) dt)² + dy² + dz²

Ship velocity: vₛ (can exceed c in coordinates)
Shape function: f(rₛ) = smooth step from 0 to 1

Exotic matter needed: ρ ≈ -(vₛ²/c²)*(∂²f/∂rₛ²)/(8πG)
Total mass: ~10^64 kg for v=10c, R=100m (Jupiter mass!)

Inside bubble: spacetime nearly flat, local physics normal
Outside bubble: normal spacetime
Bubble wall: extreme spacetime curvature, negative energy
```

### Gravitational Waves
```
Strain: h = ΔL/L
Quadrupole formula: h ≈ (2G/c⁴) * (Ï/r)
where Ï = second time derivative of quadrupole moment

Binary merger: h ~ (G*M*v²)/(c⁴*r)
```

## Integrator Comparison

| Method          | Order | Symplectic | Energy Drift | Speed  |
|-----------------|-------|------------|--------------|--------|
| Euler           | 1     | No         | O(t)         | Fast   |
| RK4             | 4     | No         | O(t)         | Medium |
| Verlet          | 2     | Yes        | Bounded      | Fast   |
| Leapfrog        | 2     | Yes        | Bounded      | Fast   |
| Adaptive RK45   | 4-5   | No         | Controlled   | Slow   |

**Recommendations:**
- Short simulations (< 100 orbits): RK4
- Long simulations (> 1000 orbits): Verlet or Leapfrog
- High accuracy needed: Adaptive RK45
- Chaotic systems: Verlet (preserves structure)

## Usage Examples

```bash
# Example 1: Run solar system simulation
python scripts/run_experiments.py \
    --scenario solar_system \
    --duration 31536000 \
    --output data/outputs/solar_system.gif

# Example 2: Interactive negative mass exploration
python src/interactive/pygame_sim.py --mode negative_mass

# Example 3: Warp drive visualization
python -c "
from src.physics.warp_drive import AlcubierreDrive
from src.visualization.spacetime_viz import plot_warp_bubble

drive = AlcubierreDrive(bubble_radius=100, max_velocity=2.0)
plot_warp_bubble(drive, output='outputs/plots/warp_bubble.png')
"

# Example 4: Energy conservation test
python -m pytest src/tests/test_conservation.py -v

# Example 5: Generate animation
python scripts/run_experiments.py \
    --scenario figure_eight \
    --duration 6.3 \
    --dt 0.001 \
    --integrator verlet \
    --output outputs/animations/figure_eight.mp4 \
    --fps 60
```

## Interactive Controls (Pygame)

**Mouse:**
- Left Click:  Add positive mass body
- Right Click: Add negative mass body
- Drag:        Set initial velocity (arrow shows direction)
- Scroll:      Zoom in/out

**Keyboard:**
- SPACE:  Pause/unpause simulation
- R:      Reset to initial state
- C:      Clear all bodies
- +/-:    Increase/decrease time speed
- G:      Cycle gravity mode (normal → negative → modified)
- T:      Toggle trajectory trails
- V:      Toggle velocity vectors
- F:      Toggle force vectors
- E:      Toggle energy display
- A:      Toggle field lines
- S:      Save screenshot
- M:      Export animation (GIF)
- 1-9:    Load pre-configured scenario
- ESC:    Quit

## Installation

```bash
# Full installation
pip install -r requirements.txt

# Minimal installation (no 3D viz, no web)
pip install -r requirements-minimal.txt
```

## Project Structure

```
antigravity-simulator/
├── src/
│   ├── physics/           # Core physics engines
│   ├── simulation/        # Numerical integrators
│   ├── visualization/     # Plotting and animation
│   ├── interactive/       # Real-time interfaces
│   ├── analysis/          # Data analysis tools
│   └── utils/            # Utilities and constants
├── config/               # Configuration files
├── scripts/              # Batch processing scripts
├── data/                 # Input scenarios and outputs
└── outputs/              # Generated plots and animations
```

## Key Features

✓ **Physics-accurate:** All formulas from GR and quantum field theory
✓ **Numerical methods:** Compared 5 integrators for stability
✓ **Interactive:** Real-time manipulation, not just batch processing
✓ **Extensible:** YAML configs, modular architecture, easy to add new physics
✓ **Tested:** Unit tests for conservation laws, orbital mechanics, exotic scenarios

## Expected Results

- **Runaway pair**: Both accelerate at ~1 m/s² (for m=1kg, r=1m, G=6.67e-11)
- **Figure-eight period**: 6.326 time units
- **Energy conservation**: |ΔE/E₀| < 10^-6 for Verlet, ~0.01 for RK4 over 1000 orbits
- **Warp drive exotic mass**: ~10^64 kg for v=10c, R=100m

## Extensions (Future Work)

1. General Relativity: Full Einstein field equations
2. Quantum Gravity: Loop quantum gravity effects
3. Black Holes: Event horizons, Hawking radiation
4. Gravitational Lensing: Light ray tracing
5. Dark Energy: Cosmological constant effects
6. Modified Gravity: MOND, f(R) gravity
7. Wormholes: Morris-Thorne traversable wormholes
8. Time Travel: Closed timelike curves
9. Higher Dimensions: Kaluza-Klein theory
10. VR/AR Interface: Immersive visualization

## License

MIT License - See LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new physics
4. Submit a pull request

## Citation

If you use this simulator in research, please cite:
```
@software{antigravity_simulator,
  title={Antigravity Physics Simulator},
  author={Physics Simulation Team},
  year={2024},
  url={https://github.com/username/antigravity-simulator}
}
```