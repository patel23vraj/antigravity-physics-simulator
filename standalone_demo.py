#!/usr/bin/env python3
"""Standalone negative mass physics demonstration."""

import numpy as np
import matplotlib.pyplot as plt
from dataclasses import dataclass
from typing import List, Dict

# Physical constants
G = 1.0  # Scaled for visualization
c = 1.0

@dataclass
class Body:
    """Represents a gravitational body."""
    mass: float
    position: np.ndarray
    velocity: np.ndarray
    name: str = ""
    
    def __post_init__(self):
        self.position = np.array(self.position, dtype=float)
        self.velocity = np.array(self.velocity, dtype=float)
        self.force = np.zeros(3)

class GravityEngine:
    """Simple N-body gravitational simulation."""
    
    def __init__(self):
        self.bodies: List[Body] = []
    
    def add_body(self, mass: float, position: np.ndarray, velocity: np.ndarray, name: str = "") -> Body:
        """Add a body to the simulation."""
        body = Body(mass, position, velocity, name)
        self.bodies.append(body)
        return body
    
    def compute_force(self, body1: Body, body2: Body) -> np.ndarray:
        """Compute gravitational force between two bodies (negative mass mode)."""
        r_vec = body2.position - body1.position
        r = np.linalg.norm(r_vec)
        
        if r == 0:
            return np.zeros(3)
        
        r_hat = r_vec / r
        
        # Negative mass interactions
        force_magnitude = G * abs(body1.mass * body2.mass) / r**2
        
        # Force direction depends on mass signs
        if body1.mass * body2.mass > 0:
            # Same sign masses: attract
            return force_magnitude * r_hat
        else:
            # Opposite sign masses: 
            if body1.mass > 0:
                return -force_magnitude * r_hat  # Repulsive for positive mass
            else:
                return force_magnitude * r_hat   # Attractive direction for negative mass
    
    def compute_accelerations(self) -> np.ndarray:
        """Compute acceleration vectors for all bodies."""
        n_bodies = len(self.bodies)
        accelerations = np.zeros((n_bodies, 3))
        
        # Reset forces
        for body in self.bodies:
            body.force = np.zeros(3)
        
        # Compute pairwise forces
        for i in range(n_bodies):
            for j in range(i + 1, n_bodies):
                force_ij = self.compute_force(self.bodies[i], self.bodies[j])
                
                # Newton's third law: F_ji = -F_ij
                self.bodies[i].force += force_ij
                self.bodies[j].force -= force_ij
        
        # Compute accelerations: a = F/m
        for i, body in enumerate(self.bodies):
            if body.mass != 0:
                accelerations[i] = body.force / body.mass
        
        return accelerations
    
    def compute_total_energy(self) -> Dict[str, float]:
        """Compute kinetic, potential, and total energy."""
        kinetic = 0.0
        potential = 0.0
        
        # Kinetic energy
        for body in self.bodies:
            kinetic += 0.5 * body.mass * np.dot(body.velocity, body.velocity)
        
        # Potential energy
        for i in range(len(self.bodies)):
            for j in range(i + 1, len(self.bodies)):
                r = np.linalg.norm(self.bodies[j].position - self.bodies[i].position)
                
                if r > 0:
                    m1, m2 = self.bodies[i].mass, self.bodies[j].mass
                    if m1 * m2 > 0:
                        # Same sign: normal potential
                        potential -= G * m1 * m2 / r
                    else:
                        # Opposite sign: positive potential energy
                        potential += G * abs(m1 * m2) / r
        
        return {
            'kinetic': kinetic,
            'potential': potential,
            'total': kinetic + potential
        }

class VerletIntegrator:
    """Velocity Verlet integrator."""
    
    def step(self, engine: GravityEngine, dt: float):
        """Advance simulation by one timestep."""
        # Get current accelerations
        current_accel = engine.compute_accelerations()
        
        # Update positions
        for i, body in enumerate(engine.bodies):
            body.position += body.velocity * dt + 0.5 * current_accel[i] * dt**2
        
        # Get new accelerations
        new_accel = engine.compute_accelerations()
        
        # Update velocities
        for i, body in enumerate(engine.bodies):
            body.velocity += 0.5 * (current_accel[i] + new_accel[i]) * dt

def run_negative_mass_demo():
    """Run negative mass runaway demonstration."""
    print("🚀 Antigravity Physics Simulator - Negative Mass Demo")
    print("=" * 50)
    
    # Setup physics
    engine = GravityEngine()
    integrator = VerletIntegrator()
    
    # Add runaway pair
    print("Adding +1 mass at (-0.5, 0)")
    print("Adding -1 mass at (+0.5, 0)")
    
    body1 = engine.add_body(mass=1.0, position=np.array([-0.5, 0, 0]), 
                           velocity=np.zeros(3), name="Positive")
    body2 = engine.add_body(mass=-1.0, position=np.array([0.5, 0, 0]), 
                           velocity=np.zeros(3), name="Negative")
    
    # Simulation parameters
    dt = 0.01
    n_steps = 500
    
    # Storage
    times = []
    positions = []
    velocities = []
    energies = []
    
    print(f"\nRunning simulation: {n_steps} steps, dt={dt}")
    print("Expected: Both masses accelerate in SAME direction (runaway!)")
    
    # Run simulation
    for step in range(n_steps):
        if step % 100 == 0:
            print(f"Step {step}/{n_steps}")
        
        # Record data
        times.append(step * dt)
        positions.append([body.position.copy() for body in engine.bodies])
        velocities.append([body.velocity.copy() for body in engine.bodies])
        
        energy = engine.compute_total_energy()
        energies.append(energy)
        
        # Integrate
        if step < n_steps - 1:
            integrator.step(engine, dt)
    
    # Convert to arrays
    times = np.array(times)
    positions = np.array(positions)
    velocities = np.array(velocities)
    
    # Analysis
    print("\n" + "=" * 50)
    print("RESULTS:")
    
    initial_pos1 = positions[0, 0, :2]
    final_pos1 = positions[-1, 0, :2]
    initial_pos2 = positions[0, 1, :2]
    final_pos2 = positions[-1, 1, :2]
    
    initial_vel1 = velocities[0, 0, :2]
    final_vel1 = velocities[-1, 0, :2]
    initial_vel2 = velocities[0, 1, :2]
    final_vel2 = velocities[-1, 1, :2]
    
    print(f"Positive mass (+1):")
    print(f"  Initial pos: [{initial_pos1[0]:.3f}, {initial_pos1[1]:.3f}]")
    print(f"  Final pos:   [{final_pos1[0]:.3f}, {final_pos1[1]:.3f}]")
    print(f"  Final vel:   [{final_vel1[0]:.3f}, {final_vel1[1]:.3f}]")
    
    print(f"Negative mass (-1):")
    print(f"  Initial pos: [{initial_pos2[0]:.3f}, {initial_pos2[1]:.3f}]")
    print(f"  Final pos:   [{final_pos2[0]:.3f}, {final_pos2[1]:.3f}]")
    print(f"  Final vel:   [{final_vel2[0]:.3f}, {final_vel2[1]:.3f}]")
    
    # Check if both moving in same direction
    same_direction = np.dot(final_vel1[:2], final_vel2[:2]) > 0
    print(f"\nBoth moving in same direction: {same_direction} {'✅' if same_direction else '❌'}")
    
    # Energy analysis
    initial_energy = energies[0]['total']
    final_energy = energies[-1]['total']
    print(f"Initial energy: {initial_energy:.6f}")
    print(f"Final energy:   {final_energy:.6f}")
    print(f"Energy positive: {final_energy > 0} {'✅' if final_energy > 0 else '❌'}")
    
    # Create plots
    print("\nCreating visualization...")
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 10))
    
    # Trajectory plot
    ax1.plot(positions[:, 0, 0], positions[:, 0, 1], 'b-', label='Positive mass', linewidth=2)
    ax1.plot(positions[:, 1, 0], positions[:, 1, 1], 'r-', label='Negative mass', linewidth=2)
    ax1.plot(positions[0, 0, 0], positions[0, 0, 1], 'bo', markersize=8, label='Start +')
    ax1.plot(positions[0, 1, 0], positions[0, 1, 1], 'ro', markersize=8, label='Start -')
    ax1.plot(positions[-1, 0, 0], positions[-1, 0, 1], 'bs', markersize=8, label='End +')
    ax1.plot(positions[-1, 1, 0], positions[-1, 1, 1], 'rs', markersize=8, label='End -')
    ax1.set_xlabel('X Position')
    ax1.set_ylabel('Y Position')
    ax1.set_title('Runaway Trajectories')
    ax1.legend()
    ax1.grid(True)
    
    # Velocity vs time
    ax2.plot(times, velocities[:, 0, 0], 'b-', label='Positive mass X-vel', linewidth=2)
    ax2.plot(times, velocities[:, 1, 0], 'r-', label='Negative mass X-vel', linewidth=2)
    ax2.set_xlabel('Time')
    ax2.set_ylabel('X Velocity')
    ax2.set_title('Velocities (Both Positive = Runaway!)')
    ax2.legend()
    ax2.grid(True)
    
    # Energy conservation
    total_energies = [e['total'] for e in energies]
    kinetic_energies = [e['kinetic'] for e in energies]
    potential_energies = [e['potential'] for e in energies]
    
    ax3.plot(times, kinetic_energies, 'g-', label='Kinetic', linewidth=2)
    ax3.plot(times, potential_energies, 'b-', label='Potential', linewidth=2)
    ax3.plot(times, total_energies, 'k-', label='Total', linewidth=2)
    ax3.set_xlabel('Time')
    ax3.set_ylabel('Energy')
    ax3.set_title('Energy (Positive Total = Exotic!)')
    ax3.legend()
    ax3.grid(True)
    
    # Separation vs time
    separations = [np.linalg.norm(pos[1] - pos[0]) for pos in positions]
    ax4.plot(times, separations, 'purple', linewidth=2)
    ax4.set_xlabel('Time')
    ax4.set_ylabel('Separation')
    ax4.set_title('Distance Between Masses')
    ax4.grid(True)
    
    plt.tight_layout()
    plt.suptitle('Negative Mass Runaway Demonstration', fontsize=16, y=0.98)
    
    print("Showing plot... Close window to continue.")
    plt.show()
    
    print("\n" + "=" * 50)
    print("🎉 Demo complete!")
    print("\nKey Physics Insights:")
    print("1. Both masses accelerate in SAME direction")
    print("2. Total energy is POSITIVE (exotic!)")
    print("3. Separation remains approximately constant")
    print("4. This violates our intuition but conserves momentum globally")
    print("\nThis is Bondi's negative mass paradox in action!")

if __name__ == "__main__":
    run_negative_mass_demo()