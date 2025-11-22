"""2D plotting and animation utilities."""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from typing import Dict, List, Optional
import imageio
from pathlib import Path

def create_animation(results: Dict, output_path: str, fps: int = 30):
    """Create animation from simulation results."""
    times = results['times']
    positions = results['positions']
    bodies = results['bodies']
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Setup trajectory plot
    ax1.set_xlabel('X Position')
    ax1.set_ylabel('Y Position')
    ax1.set_title('N-Body Simulation')
    ax1.grid(True)
    
    # Setup energy plot
    ax2.set_xlabel('Time')
    ax2.set_ylabel('Energy')
    ax2.set_title('Energy Conservation')
    ax2.grid(True)
    
    # Get plot limits
    all_positions = positions.reshape(-1, 2)
    margin = 0.1
    x_range = all_positions[:, 0].max() - all_positions[:, 0].min()
    y_range = all_positions[:, 1].max() - all_positions[:, 1].min()
    
    ax1.set_xlim(all_positions[:, 0].min() - margin * x_range,
                 all_positions[:, 0].max() + margin * x_range)
    ax1.set_ylim(all_positions[:, 1].min() - margin * y_range,
                 all_positions[:, 1].max() + margin * y_range)
    
    # Colors for bodies
    colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown', 'pink', 'gray']
    
    # Initialize plots
    body_plots = []
    trail_plots = []
    
    for i, body in enumerate(bodies):
        color = colors[i % len(colors)]
        
        # Body marker
        body_plot, = ax1.plot([], [], 'o', color=color, markersize=8, 
                             label=f'{body.name} (m={body.mass:.1f})')
        body_plots.append(body_plot)
        
        # Trail
        trail_plot, = ax1.plot([], [], '-', color=color, alpha=0.5, linewidth=1)
        trail_plots.append(trail_plot)
    
    ax1.legend()
    
    # Energy plots
    energies = results['energies']
    kinetic = [e['kinetic'] for e in energies]
    potential = [e['potential'] for e in energies]
    total = [e['total'] for e in energies]
    
    energy_line_ke, = ax2.plot([], [], 'r-', label='Kinetic')
    energy_line_pe, = ax2.plot([], [], 'b-', label='Potential')
    energy_line_total, = ax2.plot([], [], 'k-', linewidth=2, label='Total')
    
    ax2.set_xlim(times[0], times[-1])
    ax2.set_ylim(min(min(kinetic), min(potential), min(total)) * 1.1,
                 max(max(kinetic), max(potential), max(total)) * 1.1)
    ax2.legend()
    
    def animate(frame):
        # Update body positions
        for i, (body_plot, trail_plot) in enumerate(zip(body_plots, trail_plots)):
            # Current position
            current_pos = positions[frame, i, :2]
            body_plot.set_data([current_pos[0]], [current_pos[1]])
            
            # Trail (last 100 points)
            trail_start = max(0, frame - 100)
            trail_positions = positions[trail_start:frame+1, i, :2]
            trail_plot.set_data(trail_positions[:, 0], trail_positions[:, 1])
        
        # Update energy plots
        current_time = times[:frame+1]
        energy_line_ke.set_data(current_time, kinetic[:frame+1])
        energy_line_pe.set_data(current_time, potential[:frame+1])
        energy_line_total.set_data(current_time, total[:frame+1])
        
        return body_plots + trail_plots + [energy_line_ke, energy_line_pe, energy_line_total]
    
    # Create animation
    anim = animation.FuncAnimation(fig, animate, frames=len(times), 
                                  interval=1000/fps, blit=True, repeat=True)
    
    # Save animation
    output_path = Path(output_path)
    if output_path.suffix == '.gif':
        anim.save(str(output_path), writer='pillow', fps=fps)
    elif output_path.suffix == '.mp4':
        anim.save(str(output_path), writer='ffmpeg', fps=fps)
    else:
        raise ValueError(f"Unsupported format: {output_path.suffix}")
    
    plt.close(fig)
    print(f"Animation saved: {output_path}")

def plot_energy_conservation(results: Dict, save_path: Optional[str] = None):
    """Plot energy conservation over time."""
    times = results['times']
    energies = results['energies']
    
    kinetic = [e['kinetic'] for e in energies]
    potential = [e['potential'] for e in energies]
    total = [e['total'] for e in energies]
    
    plt.figure(figsize=(10, 6))
    
    plt.subplot(2, 1, 1)
    plt.plot(times, kinetic, 'r-', label='Kinetic Energy')
    plt.plot(times, potential, 'b-', label='Potential Energy')
    plt.plot(times, total, 'k-', linewidth=2, label='Total Energy')
    plt.xlabel('Time')
    plt.ylabel('Energy')
    plt.title('Energy Conservation')
    plt.legend()
    plt.grid(True)
    
    # Energy drift
    plt.subplot(2, 1, 2)
    initial_total = total[0]
    if initial_total != 0:
        drift = [(e - initial_total) / abs(initial_total) for e in total]
        plt.ylabel('Relative Energy Drift')
    else:
        drift = [e - initial_total for e in total]
        plt.ylabel('Absolute Energy Drift')
    
    plt.plot(times, drift, 'g-')
    plt.xlabel('Time')
    plt.title('Energy Drift')
    plt.grid(True)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
    
    plt.show()

def plot_trajectories(results: Dict, save_path: Optional[str] = None):
    """Plot 2D trajectories."""
    positions = results['positions']
    bodies = results['bodies']
    
    plt.figure(figsize=(10, 8))
    
    colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown', 'pink', 'gray']
    
    for i, body in enumerate(bodies):
        color = colors[i % len(colors)]
        body_positions = positions[:, i, :2]
        
        plt.plot(body_positions[:, 0], body_positions[:, 1], 
                color=color, label=f'{body.name} (m={body.mass:.1f})', alpha=0.7)
        
        # Mark start and end
        plt.plot(body_positions[0, 0], body_positions[0, 1], 'o', 
                color=color, markersize=10, markeredgecolor='black')
        plt.plot(body_positions[-1, 0], body_positions[-1, 1], 's', 
                color=color, markersize=10, markeredgecolor='black')
    
    plt.xlabel('X Position')
    plt.ylabel('Y Position')
    plt.title('Orbital Trajectories')
    plt.legend()
    plt.grid(True)
    plt.axis('equal')
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
    
    plt.show()

def plot_phase_space(results: Dict, body_index: int = 0, save_path: Optional[str] = None):
    """Plot phase space trajectory for a specific body."""
    positions = results['positions'][:, body_index, :]
    velocities = results['velocities'][:, body_index, :]
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    # Position vs velocity plots
    axes[0, 0].plot(positions[:, 0], velocities[:, 0])
    axes[0, 0].set_xlabel('X Position')
    axes[0, 0].set_ylabel('X Velocity')
    axes[0, 0].set_title('X Phase Space')
    axes[0, 0].grid(True)
    
    axes[0, 1].plot(positions[:, 1], velocities[:, 1])
    axes[0, 1].set_xlabel('Y Position')
    axes[0, 1].set_ylabel('Y Velocity')
    axes[0, 1].set_title('Y Phase Space')
    axes[0, 1].grid(True)
    
    # 3D trajectory
    axes[1, 0].plot(positions[:, 0], positions[:, 1])
    axes[1, 0].set_xlabel('X Position')
    axes[1, 0].set_ylabel('Y Position')
    axes[1, 0].set_title('XY Trajectory')
    axes[1, 0].grid(True)
    axes[1, 0].axis('equal')
    
    # Speed vs time
    speeds = np.linalg.norm(velocities, axis=1)
    axes[1, 1].plot(results['times'], speeds)
    axes[1, 1].set_xlabel('Time')
    axes[1, 1].set_ylabel('Speed')
    axes[1, 1].set_title('Speed vs Time')
    axes[1, 1].grid(True)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
    
    plt.show()