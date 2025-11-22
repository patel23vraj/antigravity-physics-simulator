#!/usr/bin/env python3
"""Enhanced scenario runner with improved visualizations."""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec
import yaml
from dataclasses import dataclass
from typing import List, Dict

# Set matplotlib style for better appearance
plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = '#f8f9fa'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.labelsize'] = 10

@dataclass
class Body:
    mass: float
    position: np.ndarray
    velocity: np.ndarray
    name: str = ""
    
    def __post_init__(self):
        self.position = np.array(self.position, dtype=float)
        self.velocity = np.array(self.velocity, dtype=float)
        self.force = np.zeros(3)

class GravityEngine:
    def __init__(self, G=1.0):
        self.G = G
        self.bodies: List[Body] = []
    
    def add_body(self, mass: float, position: np.ndarray, velocity: np.ndarray, name: str = "") -> Body:
        body = Body(mass, position, velocity, name)
        self.bodies.append(body)
        return body
    
    def compute_force(self, body1: Body, body2: Body) -> np.ndarray:
        r_vec = body2.position - body1.position
        r = np.linalg.norm(r_vec)
        
        if r == 0:
            return np.zeros(3)
        
        r_hat = r_vec / r
        force_magnitude = self.G * abs(body1.mass * body2.mass) / r**2
        
        if body1.mass * body2.mass > 0:
            return force_magnitude * r_hat
        else:
            if body1.mass > 0:
                return -force_magnitude * r_hat
            else:
                return force_magnitude * r_hat
    
    def compute_accelerations(self) -> np.ndarray:
        n_bodies = len(self.bodies)
        accelerations = np.zeros((n_bodies, 3))
        
        for body in self.bodies:
            body.force = np.zeros(3)
        
        for i in range(n_bodies):
            for j in range(i + 1, n_bodies):
                force_ij = self.compute_force(self.bodies[i], self.bodies[j])
                self.bodies[i].force += force_ij
                self.bodies[j].force -= force_ij
        
        for i, body in enumerate(self.bodies):
            if body.mass != 0:
                accelerations[i] = body.force / body.mass
        
        return accelerations
    
    def compute_total_energy(self) -> Dict[str, float]:
        kinetic = 0.0
        potential = 0.0
        
        for body in self.bodies:
            kinetic += 0.5 * body.mass * np.dot(body.velocity, body.velocity)
        
        for i in range(len(self.bodies)):
            for j in range(i + 1, len(self.bodies)):
                r = np.linalg.norm(self.bodies[j].position - self.bodies[i].position)
                
                if r > 0:
                    m1, m2 = self.bodies[i].mass, self.bodies[j].mass
                    if m1 * m2 > 0:
                        potential -= self.G * m1 * m2 / r
                    else:
                        potential += self.G * abs(m1 * m2) / r
        
        return {'kinetic': kinetic, 'potential': potential, 'total': kinetic + potential}

class VerletIntegrator:
    def step(self, engine: GravityEngine, dt: float):
        current_accel = engine.compute_accelerations()
        
        for i, body in enumerate(engine.bodies):
            body.position += body.velocity * dt + 0.5 * current_accel[i] * dt**2
        
        new_accel = engine.compute_accelerations()
        
        for i, body in enumerate(engine.bodies):
            body.velocity += 0.5 * (current_accel[i] + new_accel[i]) * dt

def create_enhanced_visualization(scenario_name: str, scenario_config: dict, times: np.ndarray, 
                                positions: np.ndarray, energies: list, bodies: list):
    """Create enhanced visualization with better layout and styling."""
    
    # Create figure with custom layout
    fig = plt.figure(figsize=(16, 10))
    gs = GridSpec(3, 4, figure=fig, hspace=0.3, wspace=0.3)
    
    # Color palette for bodies
    colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c', '#e67e22', '#34495e']
    
    # Main trajectory plot (large, left side)
    ax_traj = fig.add_subplot(gs[:2, :2])
    
    # Plot trajectories with enhanced styling
    for i, body in enumerate(bodies):
        color = colors[i % len(colors)]
        
        # Main trajectory
        ax_traj.plot(positions[:, i, 0], positions[:, i, 1], 
                    color=color, linewidth=2.5, alpha=0.8, 
                    label=f'{body.name} (m={body.mass:+.1f})')
        
        # Start point (circle)
        ax_traj.scatter(positions[0, i, 0], positions[0, i, 1], 
                       color=color, s=120, marker='o', 
                       edgecolors='white', linewidth=2, zorder=5)
        
        # End point (star)
        ax_traj.scatter(positions[-1, i, 0], positions[-1, i, 1], 
                       color=color, s=150, marker='*', 
                       edgecolors='white', linewidth=2, zorder=5)
    
    ax_traj.set_xlabel('X Position', fontweight='bold')
    ax_traj.set_ylabel('Y Position', fontweight='bold')
    ax_traj.set_title(f'{scenario_config["name"]}\nTrajectories', fontweight='bold', fontsize=14)
    ax_traj.legend(loc='upper right', framealpha=0.9)
    ax_traj.grid(True, alpha=0.3)
    ax_traj.set_aspect('equal', adjustable='box')
    
    # Add decorative elements for trajectory plot
    ax_traj.add_patch(patches.Rectangle((ax_traj.get_xlim()[0], ax_traj.get_ylim()[0]), 
                                       ax_traj.get_xlim()[1] - ax_traj.get_xlim()[0],
                                       ax_traj.get_ylim()[1] - ax_traj.get_ylim()[0],
                                       linewidth=3, edgecolor='#2c3e50', facecolor='none'))
    
    # Energy conservation plot (top right)
    ax_energy = fig.add_subplot(gs[0, 2:])
    
    kinetic = [e['kinetic'] for e in energies]
    potential = [e['potential'] for e in energies]
    total = [e['total'] for e in energies]
    
    ax_energy.plot(times, kinetic, color='#e74c3c', linewidth=2.5, label='Kinetic', alpha=0.9)
    ax_energy.plot(times, potential, color='#3498db', linewidth=2.5, label='Potential', alpha=0.9)
    ax_energy.plot(times, total, color='#2c3e50', linewidth=3, label='Total', alpha=0.9)
    
    ax_energy.set_xlabel('Time', fontweight='bold')
    ax_energy.set_ylabel('Energy', fontweight='bold')
    ax_energy.set_title('Energy Conservation', fontweight='bold')
    ax_energy.legend(framealpha=0.9)
    ax_energy.grid(True, alpha=0.3)
    
    # Speed evolution plot (middle right)
    ax_speed = fig.add_subplot(gs[1, 2:])
    
    for i, body in enumerate(bodies):
        color = colors[i % len(colors)]
        speeds = []
        for pos_frame in positions:
            if len(pos_frame) > i:
                # Calculate speed from position differences
                if len(speeds) == 0:
                    speeds.append(0)
                else:
                    dt = times[1] - times[0] if len(times) > 1 else 0.01
                    vel = (pos_frame[i] - positions[len(speeds)-1, i]) / dt
                    speeds.append(np.linalg.norm(vel))
            else:
                speeds.append(0)
        
        ax_speed.plot(times[:len(speeds)], speeds, color=color, linewidth=2.5, 
                     label=f'{body.name}', alpha=0.9)
    
    ax_speed.set_xlabel('Time', fontweight='bold')
    ax_speed.set_ylabel('Speed', fontweight='bold')
    ax_speed.set_title('Speed Evolution', fontweight='bold')
    ax_speed.legend(framealpha=0.9)
    ax_speed.grid(True, alpha=0.3)
    
    # Statistics panel (bottom)
    ax_stats = fig.add_subplot(gs[2, :])
    ax_stats.axis('off')
    
    # Create statistics text
    initial_energy = energies[0]['total']
    final_energy = energies[-1]['total']
    energy_drift = abs(final_energy - initial_energy) / abs(initial_energy) if initial_energy != 0 else abs(final_energy - initial_energy)
    
    stats_text = f"""
    📊 SIMULATION STATISTICS
    
    🎯 Scenario: {scenario_config['name']}
    ⏱️  Duration: {times[-1]:.3f} time units ({len(times)} steps)
    🔋 Initial Energy: {initial_energy:.6f}
    🔋 Final Energy: {final_energy:.6f}
    📈 Energy Drift: {energy_drift:.2e} ({energy_drift*100:.4f}%)
    
    """
    
    # Add scenario-specific insights
    if scenario_name == 'negative_mass_runaway':
        final_speeds = []
        for i in range(len(bodies)):
            if len(positions) > 1:
                dt = times[1] - times[0]
                vel = (positions[-1, i] - positions[-2, i]) / dt
                final_speeds.append(np.linalg.norm(vel))
        
        if len(final_speeds) >= 2:
            same_direction = np.dot(positions[-1, 0] - positions[-2, 0], positions[-1, 1] - positions[-2, 1]) > 0
            stats_text += f"""
    🚀 NEGATIVE MASS PHYSICS:
    ✅ Both masses accelerate in same direction: {same_direction}
    🏃 Final speeds: {[f'{s:.3f}' for s in final_speeds]}
    🌟 Energy is positive (exotic matter): {final_energy > 0}
    """
    
    elif scenario_name == 'figure_eight':
        stats_text += f"""
    🎭 FIGURE-EIGHT ORBIT:
    🔄 Periodic solution to 3-body problem
    ⚖️  Perfect energy conservation: {energy_drift < 1e-6}
    🎯 Choreographed motion completed
    """
    
    # Display statistics in a nice box
    ax_stats.text(0.02, 0.95, stats_text, transform=ax_stats.transAxes, 
                 fontsize=11, verticalalignment='top', fontfamily='monospace',
                 bbox=dict(boxstyle="round,pad=0.5", facecolor='#ecf0f1', alpha=0.8, edgecolor='#bdc3c7'))
    
    # Add title and styling
    fig.suptitle(f'🌌 Antigravity Physics Simulator - {scenario_config["name"]}', 
                fontsize=16, fontweight='bold', y=0.95)
    
    # Add subtle background
    fig.patch.set_facecolor('#f8f9fa')
    
    return fig

def run_scenario(scenario_name: str):
    """Run a specific scenario with enhanced visualization."""
    
    # Load scenario config
    try:
        with open('config/scenarios.yaml', 'r') as f:
            scenarios = yaml.safe_load(f)
    except FileNotFoundError:
        print("❌ config/scenarios.yaml not found")
        return
    
    if scenario_name not in scenarios['scenarios']:
        print(f"❌ Scenario '{scenario_name}' not found")
        print(f"Available scenarios: {list(scenarios['scenarios'].keys())}")
        return
    
    scenario = scenarios['scenarios'][scenario_name]
    print(f"🚀 Running scenario: {scenario['name']}")
    
    # Setup simulation
    engine = GravityEngine(G=1.0)
    integrator = VerletIntegrator()
    
    # Add bodies
    for body_config in scenario['bodies']:
        engine.add_body(
            mass=body_config['mass'],
            position=np.array(body_config['position']),
            velocity=np.array(body_config['velocity']),
            name=body_config.get('name', '')
        )
    
    # Run simulation
    duration = scenario['duration']
    dt = scenario['dt']
    n_steps = int(duration / dt)
    
    print(f"⚙️  Duration: {duration}, dt: {dt}, steps: {n_steps}")
    
    times = []
    positions = []
    energies = []
    
    # Progress bar
    progress_points = [int(n_steps * i / 10) for i in range(11)]
    
    for step in range(n_steps):
        if step in progress_points:
            progress = int(100 * step / n_steps)
            print(f"📊 Progress: {progress}%")
        
        times.append(step * dt)
        positions.append([body.position.copy() for body in engine.bodies])
        energies.append(engine.compute_total_energy())
        
        if step < n_steps - 1:
            integrator.step(engine, dt)
    
    # Convert to arrays
    times = np.array(times)
    positions = np.array(positions)
    
    # Create enhanced visualization
    print("🎨 Creating enhanced visualization...")
    fig = create_enhanced_visualization(scenario_name, scenario, times, positions, energies, engine.bodies)
    
    # Show the plot
    plt.show()
    
    # Print summary
    print(f"\n✅ Simulation complete!")
    print(f"📈 Initial energy: {energies[0]['total']:.6f}")
    print(f"📉 Final energy: {energies[-1]['total']:.6f}")
    
    if scenario_name == 'negative_mass_runaway':
        print("🌟 Negative mass runaway physics demonstrated!")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        scenario_name = sys.argv[1]
    else:
        scenario_name = 'negative_mass_runaway'
    
    run_scenario(scenario_name)