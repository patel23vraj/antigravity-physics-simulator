"""Real-time interactive N-body simulation with Pygame."""

import pygame
import numpy as np
import sys
from typing import List, Tuple, Optional
from ..physics.gravity_engine import GravityEngine, Body
from ..simulation.integrators import create_integrator
from ..utils.constants import G

class InteractiveSimulation:
    """Real-time N-body simulation with mouse interaction."""
    
    def __init__(self, width: int = 1200, height: int = 800, fps: int = 60):
        pygame.init()
        self.width = width
        self.height = height
        self.fps = fps
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Antigravity Physics Simulator")
        self.clock = pygame.time.Clock()
        
        # Physics
        self.gravity_engine = GravityEngine(G=1.0)  # Scaled G for visualization
        self.integrator = create_integrator('verlet')
        self.dt = 0.016  # ~60 FPS
        self.time_scale = 1.0
        self.paused = True
        
        # Visualization
        self.scale = 1.0
        self.offset = np.array([width/2, height/2])
        self.show_trails = True
        self.show_vectors = False
        self.show_energy = True
        self.trails = {}
        self.max_trail_length = 100
        
        # Interaction
        self.dragging = False
        self.drag_start = None
        self.drag_body = None
        
        # Colors
        self.colors = {
            'background': (0, 0, 0),
            'positive_mass': (100, 150, 255),
            'negative_mass': (255, 100, 100),
            'trail': (100, 100, 100),
            'velocity': (0, 255, 0),
            'force': (255, 255, 0),
            'text': (255, 255, 255)
        }
        
        self.font = pygame.font.Font(None, 24)
        self.gravity_mode = 'newtonian'
        
    def world_to_screen(self, pos: np.ndarray) -> Tuple[int, int]:
        """Convert world coordinates to screen coordinates."""
        screen_pos = pos[:2] * self.scale + self.offset
        return int(screen_pos[0]), int(screen_pos[1])
    
    def screen_to_world(self, screen_pos: Tuple[int, int]) -> np.ndarray:
        """Convert screen coordinates to world coordinates."""
        world_pos = (np.array(screen_pos) - self.offset) / self.scale
        return np.array([world_pos[0], world_pos[1], 0.0])
    
    def add_body_at_mouse(self, mouse_pos: Tuple[int, int], mass: float):
        """Add a body at mouse position."""
        world_pos = self.screen_to_world(mouse_pos)
        color = 'blue' if mass > 0 else 'red'
        body = self.gravity_engine.add_body(
            mass=mass,
            position=world_pos,
            velocity=np.zeros(3),
            radius=abs(mass) * 5 + 5,
            color=color
        )
        self.trails[id(body)] = []
        return body
    
    def handle_mouse_click(self, pos: Tuple[int, int], button: int):
        """Add body at mouse position."""
        if button == 1:  # Left click - positive mass
            self.drag_body = self.add_body_at_mouse(pos, 1.0)
            self.drag_start = pos
            self.dragging = True
        elif button == 3:  # Right click - negative mass
            self.drag_body = self.add_body_at_mouse(pos, -1.0)
            self.drag_start = pos
            self.dragging = True
    
    def handle_mouse_drag(self, current_pos: Tuple[int, int]):
        """Set initial velocity by dragging."""
        if self.dragging and self.drag_body and self.drag_start:
            # Calculate velocity from drag vector
            drag_vector = np.array(current_pos) - np.array(self.drag_start)
            velocity = drag_vector * 0.1  # Scale factor
            self.drag_body.velocity = np.array([velocity[0], velocity[1], 0.0])
    
    def handle_mouse_release(self):
        """Finish dragging."""
        self.dragging = False
        self.drag_start = None
        self.drag_body = None
    
    def handle_keyboard(self, key):
        """Handle keyboard input."""
        if key == pygame.K_SPACE:
            self.paused = not self.paused
        elif key == pygame.K_r:
            self.reset_simulation()
        elif key == pygame.K_c:
            self.gravity_engine.clear_bodies()
            self.trails.clear()
        elif key == pygame.K_PLUS or key == pygame.K_EQUALS:
            self.time_scale *= 1.2
        elif key == pygame.K_MINUS:
            self.time_scale /= 1.2
        elif key == pygame.K_g:
            modes = ['newtonian', 'negative_mass']
            current_idx = modes.index(self.gravity_mode)
            self.gravity_mode = modes[(current_idx + 1) % len(modes)]
        elif key == pygame.K_t:
            self.show_trails = not self.show_trails
        elif key == pygame.K_v:
            self.show_vectors = not self.show_vectors
        elif key == pygame.K_e:
            self.show_energy = not self.show_energy
    
    def update_physics(self, dt: float):
        """Update physics simulation."""
        if not self.paused and len(self.gravity_engine.bodies) > 0:
            # Get current state
            state = self.gravity_engine.get_state_vector()
            
            # Define derivatives function
            def derivatives(s):
                self.gravity_engine.set_state_vector(s)
                accelerations = self.gravity_engine.compute_accelerations(self.gravity_mode)
                
                # Return [velocities, accelerations] flattened
                n_bodies = len(self.gravity_engine.bodies)
                velocities = s[3*n_bodies:].reshape(n_bodies, 3)
                return np.concatenate([velocities.flatten(), accelerations.flatten()])
            
            # Integrate
            new_state = self.integrator.step(state, derivatives, dt * self.time_scale)
            self.gravity_engine.set_state_vector(new_state)
            
            # Update trails
            for body in self.gravity_engine.bodies:
                body_id = id(body)
                if body_id not in self.trails:
                    self.trails[body_id] = []
                
                screen_pos = self.world_to_screen(body.position)
                self.trails[body_id].append(screen_pos)
                
                if len(self.trails[body_id]) > self.max_trail_length:
                    self.trails[body_id].pop(0)
    
    def draw_body(self, body: Body):
        """Draw a single body."""
        screen_pos = self.world_to_screen(body.position)
        radius = max(int(abs(body.mass) * 5 + 5), 3)
        
        color = self.colors['positive_mass'] if body.mass > 0 else self.colors['negative_mass']
        pygame.draw.circle(self.screen, color, screen_pos, radius)
        pygame.draw.circle(self.screen, (255, 255, 255), screen_pos, radius, 2)
        
        # Draw velocity vector
        if self.show_vectors:
            vel_end = self.world_to_screen(body.position + body.velocity * 10)
            pygame.draw.line(self.screen, self.colors['velocity'], screen_pos, vel_end, 2)
    
    def draw_trails(self):
        """Draw trajectory trails."""
        if not self.show_trails:
            return
        
        for body in self.gravity_engine.bodies:
            body_id = id(body)
            if body_id in self.trails and len(self.trails[body_id]) > 1:
                points = self.trails[body_id]
                if len(points) > 1:
                    pygame.draw.lines(self.screen, self.colors['trail'], False, points, 1)
    
    def draw_ui(self):
        """Draw user interface."""
        y_offset = 10
        
        # Instructions
        instructions = [
            "Left Click: Add positive mass",
            "Right Click: Add negative mass",
            "Drag: Set initial velocity",
            "SPACE: Pause/Resume",
            "R: Reset, C: Clear",
            "+/-: Time speed",
            "G: Gravity mode",
            "T: Trails, V: Vectors, E: Energy"
        ]
        
        for instruction in instructions:
            text = self.font.render(instruction, True, self.colors['text'])
            self.screen.blit(text, (10, y_offset))
            y_offset += 25
        
        # Status
        status_y = y_offset + 20
        status_text = [
            f"Mode: {self.gravity_mode}",
            f"Bodies: {len(self.gravity_engine.bodies)}",
            f"Time Scale: {self.time_scale:.2f}",
            f"Paused: {self.paused}"
        ]
        
        for status in status_text:
            text = self.font.render(status, True, self.colors['text'])
            self.screen.blit(text, (10, status_y))
            status_y += 25
        
        # Energy display
        if self.show_energy and len(self.gravity_engine.bodies) > 0:
            energy = self.gravity_engine.compute_total_energy()
            energy_text = [
                f"KE: {energy['kinetic']:.3f}",
                f"PE: {energy['potential']:.3f}",
                f"Total: {energy['total']:.3f}"
            ]
            
            energy_y = self.height - 80
            for e_text in energy_text:
                text = self.font.render(e_text, True, self.colors['text'])
                self.screen.blit(text, (10, energy_y))
                energy_y += 25
    
    def draw_drag_vector(self):
        """Draw velocity vector while dragging."""
        if self.dragging and self.drag_start:
            mouse_pos = pygame.mouse.get_pos()
            pygame.draw.line(self.screen, self.colors['velocity'], 
                           self.drag_start, mouse_pos, 3)
            # Draw arrowhead
            direction = np.array(mouse_pos) - np.array(self.drag_start)
            if np.linalg.norm(direction) > 10:
                direction = direction / np.linalg.norm(direction)
                arrow_size = 10
                arrow_angle = 0.5
                
                arrow1 = mouse_pos - arrow_size * (direction + np.array([-direction[1], direction[0]]) * arrow_angle)
                arrow2 = mouse_pos - arrow_size * (direction - np.array([-direction[1], direction[0]]) * arrow_angle)
                
                pygame.draw.line(self.screen, self.colors['velocity'], mouse_pos, arrow1, 2)
                pygame.draw.line(self.screen, self.colors['velocity'], mouse_pos, arrow2, 2)
    
    def reset_simulation(self):
        """Reset simulation to initial state."""
        self.gravity_engine.clear_bodies()
        self.trails.clear()
        self.paused = True
        self.time_scale = 1.0
    
    def run(self):
        """Main simulation loop."""
        running = True
        
        while running:
            dt = self.clock.tick(self.fps) / 1000.0  # Convert to seconds
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_mouse_click(event.pos, event.button)
                elif event.type == pygame.MOUSEBUTTONUP:
                    self.handle_mouse_release()
                elif event.type == pygame.KEYDOWN:
                    self.handle_keyboard(event.key)
            
            # Handle mouse dragging
            if self.dragging:
                self.handle_mouse_drag(pygame.mouse.get_pos())
            
            # Update physics
            self.update_physics(dt)
            
            # Render
            self.screen.fill(self.colors['background'])
            self.draw_trails()
            
            for body in self.gravity_engine.bodies:
                self.draw_body(body)
            
            self.draw_drag_vector()
            self.draw_ui()
            
            pygame.display.flip()
        
        pygame.quit()

def main():
    """Run interactive simulation."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Interactive Antigravity Simulator')
    parser.add_argument('--mode', default='newtonian', 
                       choices=['newtonian', 'negative_mass'],
                       help='Gravity mode')
    parser.add_argument('--width', type=int, default=1200, help='Window width')
    parser.add_argument('--height', type=int, default=800, help='Window height')
    
    args = parser.parse_args()
    
    sim = InteractiveSimulation(args.width, args.height)
    sim.gravity_mode = args.mode
    sim.run()

if __name__ == "__main__":
    main()