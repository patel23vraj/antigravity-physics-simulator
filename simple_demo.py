#!/usr/bin/env python3
"""Simple demo of negative mass physics without pygame."""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from physics.gravity_engine import GravityEngine
from simulation.integrators import VerletIntegrator

def run_negative_mass_demo():
    """Run negative mass runaway demonstration."""
    print("🚀 Antigravity Physics Simulator - Negative Mass Demo")
    print("=" * 50)
    
    # Setup physics
    engine = GravityEngine(G=1.0)  # Scaled G for visualization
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
            state = engine.get_state_vector()
            
            def derivatives(s):
                engine.set_state_vector(s)
                accelerations = engine.compute_accelerations('negative_mass')
                n_bodies = len(engine.bodies)
                vels = s[3*n_bodies:].reshape(n_bodies, 3)
                return np.concatenate([vels.flatten(), accelerations.flatten()])
            
            new_state = integrator.step(state, derivatives, dt)
            engine.set_state_vector(new_state)
    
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
    print(f"  Initial pos: {initial_pos1}")
    print(f"  Final pos:   {final_pos1}")
    print(f"  Final vel:   {final_vel1}")
    
    print(f"Negative mass (-1):")
    print(f"  Initial pos: {initial_pos2}")
    print(f"  Final pos:   {final_pos2}")
    print(f"  Final vel:   {final_vel2}")
    
    # Check if both moving in same direction
    same_direction = np.dot(final_vel1[:2], final_vel2[:2]) > 0
    print(f"\nBoth moving in same direction: {same_direction} ✅" if same_direction else "❌")
    
    # Energy analysis
    initial_energy = energies[0]['total']
    final_energy = energies[-1]['total']
    print(f"Initial energy: {initial_energy:.6f}")
    print(f"Final energy:   {final_energy:.6f}")
    print(f"Energy positive: {final_energy > 0} ✅" if final_energy > 0 else "❌")
    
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
    # Install required packages first
    try:
        import numpy
        import matplotlib
    except ImportError:
        print("Installing required packages...")
        os.system("source venv/bin/activate && pip install numpy matplotlib")
    
    run_negative_mass_demo()