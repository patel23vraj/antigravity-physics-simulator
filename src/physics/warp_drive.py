"""Alcubierre warp drive spacetime geometry simulation."""

import numpy as np
from typing import Tuple, Dict
from ..utils.constants import G, c
from ..utils.vector_math import magnitude

class AlcubierreDrive:
    """
    Simulate Alcubierre warp drive spacetime geometry.
    
    Metric:
    ds² = -dt² + (dx - vₛ(t)f(rₛ)dt)² + dy² + dz²
    
    where:
    - vₛ(t): ship velocity function
    - f(rₛ): shape function (determines bubble profile)
    - rₛ = sqrt((x-xₛ)² + y² + z²): distance from ship
    """
    
    def __init__(self, bubble_radius: float = 100.0, 
                 wall_thickness: float = 10.0,
                 max_velocity: float = 2.0):  # in units of c
        """
        Args:
            bubble_radius: Warp bubble radius (m)
            wall_thickness: Transition region thickness (m)
            max_velocity: Maximum warp factor (multiples of c)
        """
        self.R = bubble_radius
        self.sigma = 1.0 / wall_thickness  # Steepness parameter
        self.v_max = max_velocity
        self.ship_position = np.array([0.0, 0.0, 0.0])
        self.ship_velocity = 0.0
        self.time = 0.0
    
    def shape_function(self, r: float) -> float:
        """
        Bubble shape function f(r).
        Returns value in [0, 1] indicating warp field strength.
        
        f(r) = [tanh(σ(r + R)) - tanh(σ(r - R))] / [2*tanh(σR)]
        """
        if self.sigma * self.R < 1e-10:
            return 1.0 if r < self.R else 0.0
        
        numerator = np.tanh(self.sigma * (r + self.R)) - np.tanh(self.sigma * (r - self.R))
        denominator = 2 * np.tanh(self.sigma * self.R)
        
        return numerator / denominator if denominator != 0 else 0.0
    
    def shape_function_derivative(self, r: float) -> float:
        """First derivative of shape function df/dr."""
        if r == 0:
            return 0.0
        
        sech_plus = 1.0 / np.cosh(self.sigma * (r + self.R))
        sech_minus = 1.0 / np.cosh(self.sigma * (r - self.R))
        denominator = 2 * np.tanh(self.sigma * self.R)
        
        return self.sigma * (sech_plus**2 - sech_minus**2) / denominator if denominator != 0 else 0.0
    
    def shape_function_second_derivative(self, r: float) -> float:
        """Second derivative of shape function d²f/dr²."""
        if r == 0:
            return 0.0
        
        tanh_plus = np.tanh(self.sigma * (r + self.R))
        tanh_minus = np.tanh(self.sigma * (r - self.R))
        sech_plus = 1.0 / np.cosh(self.sigma * (r + self.R))
        sech_minus = 1.0 / np.cosh(self.sigma * (r - self.R))
        
        denominator = 2 * np.tanh(self.sigma * self.R)
        
        term1 = -2 * self.sigma**2 * tanh_plus * sech_plus**2
        term2 = 2 * self.sigma**2 * tanh_minus * sech_minus**2
        
        return (term1 + term2) / denominator if denominator != 0 else 0.0
    
    def compute_exotic_matter_density(self, position: np.ndarray) -> float:
        """
        Energy density required for warp bubble (NEGATIVE).
        
        Formula (simplified):
        ρ ≈ -(vₛ²/c²) * (∂²f/∂rₛ²) / (8πG)
        
        Negative energy required at bubble wall.
        """
        r = magnitude(position - self.ship_position)
        
        if r == 0:
            return 0.0
        
        d2f_dr2 = self.shape_function_second_derivative(r)
        velocity_factor = (self.ship_velocity / c)**2
        
        rho = -velocity_factor * d2f_dr2 / (8 * np.pi * G)
        
        return rho
    
    def proper_time_dilation(self, position: np.ndarray) -> float:
        """
        Time dilation factor inside vs outside bubble.
        Inside bubble: dt_proper ≈ dt_coordinate (nearly flat spacetime)
        """
        r = magnitude(position - self.ship_position)
        f_val = self.shape_function(r)
        
        # Simplified approximation
        # Inside bubble (f ≈ 1): minimal time dilation
        # Outside bubble (f ≈ 0): normal time
        dilation_factor = 1.0 - 0.1 * f_val * (self.ship_velocity / c)**2
        
        return max(dilation_factor, 0.1)  # Prevent negative time dilation
    
    def trajectory(self, t: float) -> np.ndarray:
        """
        Ship worldline (can exceed c in coordinate velocity).
        
        Coordinate velocity: v_coord = dx/dt can be > c
        Local velocity: always < c inside bubble
        """
        # Simple constant velocity trajectory
        x = self.ship_velocity * c * t
        return np.array([x, 0.0, 0.0])
    
    def set_ship_velocity(self, velocity: float):
        """Set ship velocity in units of c."""
        self.ship_velocity = min(abs(velocity), self.v_max)
    
    def update_ship_position(self, dt: float):
        """Update ship position based on current velocity."""
        self.time += dt
        self.ship_position = self.trajectory(self.time)
    
    def total_exotic_mass(self) -> float:
        """
        Estimate total exotic matter mass required.
        
        Rough integration over bubble wall volume.
        """
        # Volume of spherical shell at bubble wall
        wall_volume = 4 * np.pi * self.R**2 * (1.0 / self.sigma)
        
        # Average energy density at wall
        avg_density = -(self.ship_velocity / c)**2 / (8 * np.pi * G * (1.0 / self.sigma)**2)
        
        total_mass = avg_density * wall_volume
        
        return total_mass
    
    def energy_requirements(self) -> Dict[str, float]:
        """Calculate energy requirements for warp drive."""
        total_mass = self.total_exotic_mass()
        
        # Convert to more understandable units
        jupiter_mass = 1.898e27  # kg
        earth_mass = 5.972e24   # kg
        
        return {
            'total_exotic_mass_kg': total_mass,
            'jupiter_masses': total_mass / jupiter_mass,
            'earth_masses': total_mass / earth_mass,
            'bubble_radius_m': self.R,
            'wall_thickness_m': 1.0 / self.sigma,
            'warp_factor': self.ship_velocity,
            'coordinate_velocity_ms': self.ship_velocity * c
        }