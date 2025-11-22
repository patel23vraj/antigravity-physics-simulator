"""N-body gravitational dynamics with support for exotic physics."""

import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from ..utils.constants import G, c
from ..utils.vector_math import distance, unit_vector, magnitude

@dataclass
class Body:
    """Represents a gravitational body."""
    mass: float
    position: np.ndarray
    velocity: np.ndarray
    radius: float = 1.0
    name: str = ""
    color: str = "blue"
    
    def __post_init__(self):
        self.position = np.array(self.position, dtype=float)
        self.velocity = np.array(self.velocity, dtype=float)
        self.force = np.zeros(3)
        self.acceleration = np.zeros(3)

class GravityEngine:
    """
    N-body gravitational dynamics with support for:
    - Standard Newtonian gravity
    - Negative mass interactions
    - Relativistic corrections (post-Newtonian approximation)
    - Gravitational shielding
    """
    
    def __init__(self, G: float = G, c: float = c, softening: float = 0.0):
        """
        Args:
            G: Gravitational constant (m³/kg/s²)
            c: Speed of light (m/s)
            softening: Softening length to prevent singularities
        """
        self.G = G
        self.c = c
        self.softening = softening
        self.bodies: List[Body] = []
        self.time = 0.0
    
    def add_body(self, mass: float, position: np.ndarray, velocity: np.ndarray, 
                 radius: float = 1.0, name: str = "", color: str = None) -> Body:
        """Add a body to the simulation."""
        if color is None:
            color = "blue" if mass > 0 else "red"
        
        body = Body(mass, position, velocity, radius, name, color)
        self.bodies.append(body)
        return body
    
    def compute_force(self, body1: Body, body2: Body, 
                      mode: str = 'newtonian') -> np.ndarray:
        """
        Compute gravitational force between two bodies.
        
        Modes:
        - 'newtonian': F = G * m1 * m2 / r²
        - 'negative_mass': Handle negative mass interactions
        - 'relativistic': Include 1PN corrections
        - 'modified': Custom gravity law (e.g., MOND)
        
        Returns:
            Force vector (3D) in Newtons
        """
        r_vec = body2.position - body1.position
        r = magnitude(r_vec)
        
        # Apply softening to prevent singularities
        r_eff = np.sqrt(r**2 + self.softening**2)
        
        if r_eff == 0:
            return np.zeros(3)
        
        r_hat = r_vec / r_eff
        
        if mode == 'newtonian':
            # Standard Newtonian gravity: F = -G * m1 * m2 / r² * r_hat
            force_magnitude = self.G * body1.mass * body2.mass / r_eff**2
            return force_magnitude * r_hat
        
        elif mode == 'negative_mass':
            # Negative mass interactions
            # Force magnitude is always attractive in direction calculation
            # But sign of masses determines actual direction
            force_magnitude = self.G * abs(body1.mass * body2.mass) / r_eff**2
            
            # Force direction depends on mass signs
            if body1.mass * body2.mass > 0:
                # Same sign masses: attract
                return force_magnitude * r_hat
            else:
                # Opposite sign masses: 
                # Force on positive mass is repulsive
                # Force on negative mass is attractive (in coordinate direction)
                if body1.mass > 0:
                    return -force_magnitude * r_hat  # Repulsive for positive mass
                else:
                    return force_magnitude * r_hat   # Attractive direction for negative mass
        
        elif mode == 'relativistic':
            # Post-Newtonian corrections (1PN order)
            v1_sq = np.dot(body1.velocity, body1.velocity)
            v2_sq = np.dot(body2.velocity, body2.velocity)
            v1_dot_v2 = np.dot(body1.velocity, body2.velocity)
            n_dot_v1 = np.dot(r_hat, body1.velocity)
            n_dot_v2 = np.dot(r_hat, body2.velocity)
            
            # Newtonian term
            F_N = self.G * body1.mass * body2.mass / r_eff**2
            
            # 1PN corrections
            beta = self.G * (body1.mass + body2.mass) / (r_eff * self.c**2)
            eta = body1.mass * body2.mass / (body1.mass + body2.mass)**2
            
            correction = (1 - 2*(2 + eta)*beta - 
                         (1 + 3*eta)*(v1_sq + v2_sq)/(2*self.c**2) +
                         2*(1 + eta)*v1_dot_v2/self.c**2 -
                         1.5*(n_dot_v1 - n_dot_v2)**2/self.c**2)
            
            return F_N * correction * r_hat
        
        else:
            raise ValueError(f"Unknown gravity mode: {mode}")
    
    def compute_accelerations(self, mode: str = 'newtonian') -> np.ndarray:
        """Compute acceleration vectors for all bodies."""
        n_bodies = len(self.bodies)
        accelerations = np.zeros((n_bodies, 3))
        
        # Reset forces
        for body in self.bodies:
            body.force = np.zeros(3)
        
        # Compute pairwise forces
        for i in range(n_bodies):
            for j in range(i + 1, n_bodies):
                force_ij = self.compute_force(self.bodies[i], self.bodies[j], mode)
                
                # Newton's third law: F_ji = -F_ij
                self.bodies[i].force += force_ij
                self.bodies[j].force -= force_ij
        
        # Compute accelerations: a = F/m
        for i, body in enumerate(self.bodies):
            if body.mass != 0:
                accelerations[i] = body.force / body.mass
                body.acceleration = accelerations[i]
            else:
                accelerations[i] = np.zeros(3)
                body.acceleration = np.zeros(3)
        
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
                r = distance(self.bodies[i].position, self.bodies[j].position)
                r_eff = np.sqrt(r**2 + self.softening**2)
                
                if r_eff > 0:
                    # Handle negative mass potential energy
                    m1, m2 = self.bodies[i].mass, self.bodies[j].mass
                    if m1 * m2 > 0:
                        # Same sign: normal potential
                        potential -= self.G * m1 * m2 / r_eff
                    else:
                        # Opposite sign: positive potential energy
                        potential += self.G * abs(m1 * m2) / r_eff
        
        return {
            'kinetic': kinetic,
            'potential': potential,
            'total': kinetic + potential
        }
    
    def compute_center_of_mass(self) -> Tuple[np.ndarray, np.ndarray]:
        """Compute center of mass position and velocity."""
        total_mass = sum(body.mass for body in self.bodies)
        
        if total_mass == 0:
            return np.zeros(3), np.zeros(3)
        
        com_pos = sum(body.mass * body.position for body in self.bodies) / total_mass
        com_vel = sum(body.mass * body.velocity for body in self.bodies) / total_mass
        
        return com_pos, com_vel
    
    def compute_angular_momentum(self) -> np.ndarray:
        """Compute total angular momentum vector."""
        L_total = np.zeros(3)
        
        for body in self.bodies:
            L_total += body.mass * np.cross(body.position, body.velocity)
        
        return L_total
    
    def compute_virial_ratio(self) -> float:
        """Compute virial ratio: η = -PE / (2*KE)."""
        energy = self.compute_total_energy()
        
        if energy['kinetic'] == 0:
            return float('inf')
        
        return -energy['potential'] / (2 * energy['kinetic'])
    
    def get_state_vector(self) -> np.ndarray:
        """Get current state as a flat vector [pos, vel] for all bodies."""
        state = []
        for body in self.bodies:
            state.extend(body.position)
            state.extend(body.velocity)
        return np.array(state)
    
    def set_state_vector(self, state: np.ndarray):
        """Set state from flat vector."""
        idx = 0
        for body in self.bodies:
            body.position = state[idx:idx+3].copy()
            body.velocity = state[idx+3:idx+6].copy()
            idx += 6
    
    def clear_bodies(self):
        """Remove all bodies from simulation."""
        self.bodies.clear()
        self.time = 0.0