#!/usr/bin/env python3
"""Run batch simulations and generate outputs."""

import argparse
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from physics.gravity_engine import GravityEngine
from simulation.integrators import create_integrator
from utils.config_loader import ConfigLoader
from visualization.plotter_2d import create_animation

def load_scenario(scenario_name: str, config_loader: ConfigLoader):
    """Load scenario configuration."""
    scenarios = config_loader.get_scenarios()
    
    if scenario_name not in scenarios['scenarios']:
        raise ValueError(f"Unknown scenario: {scenario_name}")
    
    return scenarios['scenarios'][scenario_name]

def setup_simulation(scenario: dict):
    """Setup simulation from scenario configuration."""
    gravity_engine = GravityEngine()
    
    # Add bodies
    for body_config in scenario['bodies']:
        gravity_engine.add_body(
            mass=body_config['mass'],
            position=np.array(body_config['position']),
            velocity=np.array(body_config['velocity']),
            radius=body_config.get('radius', 1.0),
            name=body_config.get('name', ''),
            color=body_config.get('color', 'blue')
        )
    
    return gravity_engine

def run_simulation(gravity_engine: GravityEngine, scenario: dict, integrator_name: str = 'verlet'):
    """Run the simulation and collect data."""
    integrator = create_integrator(integrator_name)
    
    duration = scenario['duration']
    dt = scenario['dt']
    mode = scenario.get('mode', 'newtonian')
    
    n_steps = int(duration / dt)
    
    # Storage for results
    times = []
    positions = []
    velocities = []
    energies = []
    
    print(f"Running simulation: {n_steps} steps, dt={dt}")
    
    for step in range(n_steps):
        if step % 1000 == 0:
            print(f"Step {step}/{n_steps} ({100*step/n_steps:.1f}%)")
        
        # Record data
        times.append(step * dt)
        
        # Store positions and velocities
        step_positions = []
        step_velocities = []
        for body in gravity_engine.bodies:
            step_positions.append(body.position.copy())
            step_velocities.append(body.velocity.copy())
        
        positions.append(step_positions)
        velocities.append(step_velocities)
        
        # Store energy
        energy = gravity_engine.compute_total_energy()
        energies.append(energy)
        
        # Integrate
        if step < n_steps - 1:  # Don't integrate on last step
            state = gravity_engine.get_state_vector()
            
            def derivatives(s):
                gravity_engine.set_state_vector(s)
                accelerations = gravity_engine.compute_accelerations(mode)
                
                n_bodies = len(gravity_engine.bodies)
                velocities = s[3*n_bodies:].reshape(n_bodies, 3)
                return np.concatenate([velocities.flatten(), accelerations.flatten()])
            
            new_state = integrator.step(state, derivatives, dt)
            gravity_engine.set_state_vector(new_state)
    
    return {
        'times': np.array(times),
        'positions': np.array(positions),
        'velocities': np.array(velocities),
        'energies': energies,
        'bodies': gravity_engine.bodies
    }

def analyze_results(results: dict):
    """Analyze simulation results."""
    times = results['times']
    energies = results['energies']
    
    # Energy conservation
    total_energies = [e['total'] for e in energies]
    initial_energy = total_energies[0]
    
    if initial_energy != 0:
        energy_drift = [(e - initial_energy) / abs(initial_energy) for e in total_energies]
        max_drift = max(abs(d) for d in energy_drift)
    else:
        energy_drift = [e - initial_energy for e in total_energies]
        max_drift = max(abs(d) for d in energy_drift)
    
    print(f"\nAnalysis Results:")
    print(f"Initial energy: {initial_energy:.6e}")
    print(f"Final energy: {total_energies[-1]:.6e}")
    print(f"Maximum energy drift: {max_drift:.6e}")
    
    return {
        'energy_drift': energy_drift,
        'max_energy_drift': max_drift
    }

def create_plots(results: dict, analysis: dict, output_dir: Path, scenario_name: str):
    """Create analysis plots."""
    times = results['times']
    energies = results['energies']
    positions = results['positions']
    
    # Energy plot
    plt.figure(figsize=(12, 8))
    
    plt.subplot(2, 2, 1)
    kinetic = [e['kinetic'] for e in energies]
    potential = [e['potential'] for e in energies]
    total = [e['total'] for e in energies]
    
    plt.plot(times, kinetic, label='Kinetic', color='red')
    plt.plot(times, potential, label='Potential', color='blue')
    plt.plot(times, total, label='Total', color='black', linewidth=2)
    plt.xlabel('Time')
    plt.ylabel('Energy')
    plt.title('Energy Conservation')
    plt.legend()
    plt.grid(True)
    
    # Energy drift
    plt.subplot(2, 2, 2)
    plt.plot(times, analysis['energy_drift'])
    plt.xlabel('Time')
    plt.ylabel('Relative Energy Drift')
    plt.title(f'Energy Drift (max: {analysis["max_energy_drift"]:.2e})')
    plt.grid(True)
    
    # Trajectory plot
    plt.subplot(2, 1, 2)
    colors = ['red', 'blue', 'green', 'orange', 'purple']
    
    for i, body in enumerate(results['bodies']):
        body_positions = positions[:, i, :]
        color = colors[i % len(colors)]
        plt.plot(body_positions[:, 0], body_positions[:, 1], 
                color=color, label=f'{body.name} (m={body.mass})', alpha=0.7)
        
        # Mark start and end
        plt.plot(body_positions[0, 0], body_positions[0, 1], 'o', color=color, markersize=8)
        plt.plot(body_positions[-1, 0], body_positions[-1, 1], 's', color=color, markersize=8)
    
    plt.xlabel('X Position')
    plt.ylabel('Y Position')
    plt.title('Trajectories')
    plt.legend()
    plt.grid(True)
    plt.axis('equal')
    
    plt.tight_layout()
    
    # Save plot
    plot_path = output_dir / f'{scenario_name}_analysis.png'
    plt.savefig(plot_path, dpi=150, bbox_inches='tight')
    print(f"Saved analysis plot: {plot_path}")
    
    plt.show()

def main():
    parser = argparse.ArgumentParser(description='Run physics simulations')
    parser.add_argument('--scenario', required=True, help='Scenario name')
    parser.add_argument('--integrator', default='verlet', 
                       choices=['euler', 'rk4', 'verlet', 'leapfrog', 'adaptive'],
                       help='Integration method')
    parser.add_argument('--output', help='Output file path')
    parser.add_argument('--duration', type=float, help='Override simulation duration')
    parser.add_argument('--dt', type=float, help='Override timestep')
    
    args = parser.parse_args()
    
    # Setup paths
    project_root = Path(__file__).parent.parent
    config_dir = project_root / 'config'
    output_dir = project_root / 'outputs' / 'plots'
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load configuration
    config_loader = ConfigLoader(str(config_dir))
    scenario = load_scenario(args.scenario, config_loader)
    
    # Override parameters if specified
    if args.duration:
        scenario['duration'] = args.duration
    if args.dt:
        scenario['dt'] = args.dt
    
    print(f"Running scenario: {scenario['name']}")
    print(f"Duration: {scenario['duration']}, dt: {scenario['dt']}")
    print(f"Integrator: {args.integrator}")
    
    # Setup and run simulation
    gravity_engine = setup_simulation(scenario)
    results = run_simulation(gravity_engine, scenario, args.integrator)
    
    # Analyze results
    analysis = analyze_results(results)
    
    # Create plots
    create_plots(results, analysis, output_dir, args.scenario)
    
    # Create animation if requested
    if args.output:
        output_path = Path(args.output)
        if output_path.suffix in ['.gif', '.mp4']:
            print(f"Creating animation: {output_path}")
            create_animation(results, str(output_path))
    
    print("Simulation complete!")

if __name__ == "__main__":
    main()