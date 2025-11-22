"""Special and general relativity effects."""

import numpy as np
from typing import Tuple, Dict
from ..utils.constants import c, G
from ..utils.vector_math import magnitude, dot_product

class RelativisticCorrections:
    """
    Implement relativistic corrections to Newtonian gravity.
    
    Post-Newtonian approximation for weak fields and slow motion.
    """
    
    def __init__(self, c: float = c, G: float = G):
        self.c = c
        self.G = G
    
    def lorentz_factor(self, velocity: np.ndarray) -> float:
        """Compute Lorentz factor γ = 1/√(1 - v²/c²)."""
        v_sq = dot_product(velocity, velocity)
        beta_sq = v_sq / self.c**2
        
        if beta_sq >= 1.0:
            return float('inf')  # Superluminal
        
        return 1.0 / np.sqrt(1.0 - beta_sq)
    
    def time_dilation(self, velocity: np.ndarray) -> float:
        """Time dilation factor dt_proper/dt_coordinate."""
        return 1.0 / self.lorentz_factor(velocity)
    
    def length_contraction(self, velocity: np.ndarray, proper_length: float) -> float:
        """Length contraction in direction of motion."""
        return proper_length / self.lorentz_factor(velocity)
    
    def relativistic_momentum(self, mass: float, velocity: np.ndarray) -> np.ndarray:
        """Relativistic momentum p = γmv."""
        gamma = self.lorentz_factor(velocity)
        return gamma * mass * velocity
    
    def relativistic_energy(self, mass: float, velocity: np.ndarray) -> float:
        """Total relativistic energy E = γmc²."""
        gamma = self.lorentz_factor(velocity)
        return gamma * mass * self.c**2
    
    def kinetic_energy_relativistic(self, mass: float, velocity: np.ndarray) -> float:
        """Relativistic kinetic energy KE = (γ - 1)mc²."""
        gamma = self.lorentz_factor(velocity)
        return (gamma - 1) * mass * self.c**2
    
    def post_newtonian_acceleration(self, body1_mass: float, body1_vel: np.ndarray,
                                   body2_mass: float, body2_vel: np.ndarray,
                                   separation_vector: np.ndarray) -> np.ndarray:
        """
        1PN (first post-Newtonian) correction to acceleration.
        
        Includes velocity-dependent terms and gravitational redshift effects.
        """
        r = magnitude(separation_vector)
        if r == 0:
            return np.zeros(3)
        
        r_hat = separation_vector / r
        
        # Newtonian acceleration
        a_N = self.G * body2_mass / r**2 * r_hat
        
        # Velocity terms
        v1_sq = dot_product(body1_vel, body1_vel)
        v2_sq = dot_product(body2_vel, body2_vel)
        v1_dot_v2 = dot_product(body1_vel, body2_vel)
        n_dot_v1 = dot_product(r_hat, body1_vel)
        n_dot_v2 = dot_product(r_hat, body2_vel)
        
        # 1PN parameters
        beta = self.G * (body1_mass + body2_mass) / (r * self.c**2)
        eta = body1_mass * body2_mass / (body1_mass + body2_mass)**2
        
        # 1PN correction terms
        correction = (1 - 2*(2 + eta)*beta - 
                     (1 + 3*eta)*(v1_sq + v2_sq)/(2*self.c**2) +
                     2*(1 + eta)*v1_dot_v2/self.c**2 -
                     1.5*(n_dot_v1 - n_dot_v2)**2/self.c**2)
        
        # Velocity-dependent terms
        vel_correction = (4*self.G*body2_mass/r * body1_vel/self.c**2 -
                         self.G*body2_mass/r * body2_vel/self.c**2 * 
                         (4 - 2*body2_mass/(body1_mass + body2_mass)))
        
        return a_N * correction + vel_correction
    
    def gravitational_redshift(self, mass: float, radius: float) -> float:
        """
        Gravitational redshift factor.
        
        z = √(1 - 2GM/(rc²)) - 1 ≈ -GM/(rc²) for weak fields
        """
        if radius == 0:
            return float('inf')
        
        phi = self.G * mass / (radius * self.c**2)
        
        if phi >= 0.5:  # Schwarzschild radius
            return float('inf')
        
        return np.sqrt(1 - 2*phi) - 1
    
    def schwarzschild_radius(self, mass: float) -> float:
        """Schwarzschild radius rs = 2GM/c²."""
        return 2 * self.G * mass / self.c**2
    
    def escape_velocity_relativistic(self, mass: float, radius: float) -> float:
        """
        Relativistic escape velocity.
        
        For r > rs: v_esc = c√(2GM/(rc²)) = c√(rs/r)
        """
        if radius <= self.schwarzschild_radius(mass):
            return self.c  # At or inside event horizon
        
        return self.c * np.sqrt(2 * self.G * mass / (radius * self.c**2))
    
    def orbital_frequency_correction(self, mass1: float, mass2: float, 
                                   semi_major_axis: float) -> float:
        """
        Post-Newtonian correction to orbital frequency.
        
        Includes relativistic effects on orbital motion.
        """
        M = mass1 + mass2
        mu = mass1 * mass2 / M
        
        # Newtonian frequency
        omega_N = np.sqrt(self.G * M / semi_major_axis**3)
        
        # 1PN correction
        eta = mu / M
        x = (self.G * M / (semi_major_axis * self.c**2))**(1/3)
        
        correction = 1 + (3 - eta/3) * x**2
        
        return omega_N * correction
    
    def gravitational_wave_frequency_evolution(self, mass1: float, mass2: float,
                                             initial_frequency: float,
                                             time: float) -> float:
        """
        Frequency evolution due to gravitational wave energy loss.
        
        df/dt = (96π/5) * (πGM f)^(11/3) * η / c⁵
        """
        M = mass1 + mass2
        eta = mass1 * mass2 / M**2
        
        # Chirp mass
        M_chirp = M * eta**(3/5)
        
        # Frequency evolution (leading order)
        f_dot = (96 * np.pi / 5) * (np.pi * self.G * M_chirp)**(11/3) * \
                initial_frequency**(11/3) / self.c**5
        
        # Simple integration (assumes constant f_dot)
        return initial_frequency + f_dot * time
    
    def tidal_acceleration(self, central_mass: float, test_mass_pos: np.ndarray,
                          companion_pos: np.ndarray, companion_mass: float) -> np.ndarray:
        """
        Tidal acceleration due to differential gravitational field.
        
        Used for computing tidal effects in binary systems.
        """
        # Vector from companion to test mass
        r_vec = test_mass_pos - companion_pos
        r = magnitude(r_vec)
        
        if r == 0:
            return np.zeros(3)
        
        r_hat = r_vec / r
        
        # Distance from central mass to companion
        R_vec = companion_pos
        R = magnitude(R_vec)
        
        if R == 0:
            return np.zeros(3)
        
        R_hat = R_vec / R
        
        # Tidal acceleration (leading order)
        tidal_accel = (self.G * central_mass / R**3) * \
                     (3 * dot_product(r_hat, R_hat) * R_hat - r_hat)
        
        return tidal_accel
    
    def frame_dragging_effect(self, central_mass: float, angular_momentum: np.ndarray,
                             position: np.ndarray) -> np.ndarray:
        """
        Lense-Thirring (frame-dragging) effect.
        
        Approximate effect of rotating mass on spacetime.
        """
        r = magnitude(position)
        if r == 0:
            return np.zeros(3)
        
        r_hat = position / r
        
        # Frame-dragging acceleration (very approximate)
        # Full calculation requires tensor analysis
        prefactor = 2 * self.G / (self.c**2 * r**3)
        
        # Cross product of angular momentum with position
        cross_term = np.cross(angular_momentum, position)
        
        return prefactor * cross_term / r**2
    
    def geodetic_precession(self, orbital_angular_momentum: np.ndarray,
                           central_mass: float, orbital_radius: float) -> float:
        """
        Geodetic precession rate (de Sitter effect).
        
        Precession of orbit due to spacetime curvature.
        """
        if orbital_radius == 0:
            return 0.0
        
        # Precession rate (radians per orbit)
        precession_rate = 6 * np.pi * self.G * central_mass / \
                         (self.c**2 * orbital_radius)
        
        return precession_rate