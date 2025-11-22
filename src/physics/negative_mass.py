"""Negative mass and exotic matter physics."""

import numpy as np
from typing import Tuple, Dict, List
from ..utils.constants import G, c, hbar
from ..utils.vector_math import magnitude, normalize

class NegativeMassSystem:
    """
    Simulate negative mass and exotic matter effects.
    
    Key Concepts:
    1. Negative gravitational mass: repels positive mass
    2. Negative inertial mass: F = ma, but a is opposite to F
    3. Bondi's paradox: +m and -m pair accelerates forever
    4. Negative mass can have positive energy density
    """
    
    def __init__(self, G: float = G, c: float = c):
        self.G = G
        self.c = c
    
    def runaway_acceleration(self, m_pos: float, m_neg: float, 
                            separation: float) -> Tuple[float, float]:
        """
        Compute runaway acceleration for +m/-m pair.
        
        Physics:
        Force on +m from -m: F = +G*m_pos*|m_neg|/r² (repulsive)
        Acceleration of +m: a+ = F/m_pos = G*|m_neg|/r²
        
        Force on -m from +m: F = -G*m_pos*|m_neg|/r² (attractive in direction)
        Acceleration of -m: a- = F/|m_neg| = -(-G*m_pos/r²) = G*m_pos/r²
        
        Both accelerate in SAME direction → runaway!
        If m_pos = |m_neg|, a+ = a- → constant separation
        
        Returns:
            (acceleration_positive, acceleration_negative)
        """
        if separation <= 0:
            return 0.0, 0.0
        
        # Both accelerations are in the same direction (away from negative mass)
        a_pos = self.G * abs(m_neg) / separation**2
        a_neg = self.G * abs(m_pos) / separation**2
        
        return a_pos, a_neg
    
    def runaway_dynamics(self, m_pos: float, m_neg: float, 
                        initial_separation: float, time: float) -> Dict[str, float]:
        """
        Analytical solution for runaway pair dynamics.
        
        For equal magnitude masses (m_pos = |m_neg| = m):
        - Constant acceleration: a = G*m/r₀²
        - Velocity: v(t) = a*t
        - Position: x(t) = x₀ + (1/2)*a*t²
        - Separation remains constant: r₀
        
        Returns:
            Dictionary with positions, velocities, and energy
        """
        m_neg_abs = abs(m_neg)
        
        if abs(m_pos - m_neg_abs) < 1e-10:
            # Equal magnitude case - constant separation
            acceleration = self.G * m_pos / initial_separation**2
            
            velocity = acceleration * time
            displacement = 0.5 * acceleration * time**2
            
            # Energy calculation
            kinetic_energy = 0.5 * m_pos * velocity**2 + 0.5 * m_neg_abs * velocity**2
            potential_energy = self.G * m_pos * m_neg_abs / initial_separation
            total_energy = kinetic_energy + potential_energy  # Positive for runaway pair
            
            return {
                'acceleration': acceleration,
                'velocity': velocity,
                'displacement': displacement,
                'separation': initial_separation,
                'kinetic_energy': kinetic_energy,
                'potential_energy': potential_energy,
                'total_energy': total_energy
            }
        else:
            # Unequal masses - separation changes
            # More complex dynamics, requires numerical integration
            raise NotImplementedError("Unequal mass runaway dynamics requires numerical integration")
    
    def negative_energy_density(self, field_value: float, field_gradient: float,
                               field_time_derivative: float, potential_value: float = 0.0) -> float:
        """
        Compute energy density of exotic matter field.
        
        For scalar field φ:
        ρ = (1/2)*(∂φ/∂t)² + (1/2)*(∇φ)² + V(φ)
        
        Negative energy requires:
        - Kinetic term negative: (∂φ/∂t)² < 0 (impossible classically)
        - Or potential term negative: V(φ) < 0 sufficiently
        - Or gradient term with opposite sign (phantom energy)
        
        Args:
            field_value: φ
            field_gradient: |∇φ|
            field_time_derivative: ∂φ/∂t
            potential_value: V(φ)
        
        Returns:
            Energy density (can be negative)
        """
        kinetic_term = 0.5 * field_time_derivative**2
        gradient_term = 0.5 * field_gradient**2
        potential_term = potential_value
        
        return kinetic_term + gradient_term + potential_term
    
    def casimir_effect_force(self, separation: float, plate_area: float = 1.0) -> float:
        """
        Casimir force between parallel plates (negative energy).
        
        F = -π²*ℏ*c*A / (240*d⁴)
        where d = separation, A = plate area
        
        Negative force → attraction due to negative vacuum energy
        
        Args:
            separation: Distance between plates (m)
            plate_area: Area of plates (m²)
        
        Returns:
            Force (negative = attractive)
        """
        if separation <= 0:
            return 0.0
        
        force = -np.pi**2 * hbar * self.c * plate_area / (240 * separation**4)
        return force
    
    def casimir_energy_density(self, separation: float) -> float:
        """
        Casimir energy density between plates.
        
        ρ = -π²*ℏ*c / (720*d⁴)
        
        Always negative - this is the source of the attractive force.
        """
        if separation <= 0:
            return 0.0
        
        return -np.pi**2 * hbar * self.c / (720 * separation**4)
    
    def hawking_radiation_temperature(self, black_hole_mass: float) -> float:
        """
        Hawking temperature for black hole.
        
        T = ℏ*c³ / (8π*G*M*k_B)
        
        Negative mass black holes would have negative temperature
        (though this is highly speculative).
        """
        from ..utils.constants import k_B
        
        if black_hole_mass == 0:
            return float('inf')
        
        temperature = hbar * self.c**3 / (8 * np.pi * self.G * abs(black_hole_mass) * k_B)
        
        # Negative mass → negative temperature (speculative)
        if black_hole_mass < 0:
            temperature = -temperature
        
        return temperature
    
    def exotic_matter_requirements(self, warp_velocity: float, bubble_radius: float,
                                  wall_thickness: float) -> Dict[str, float]:
        """
        Calculate exotic matter requirements for warp drive.
        
        Energy density: ρ ≈ -(v²/c²) * (∂²f/∂r²) / (8πG)
        Total mass: M ≈ -4π * R² * σ * (v²/c²) / G
        
        Args:
            warp_velocity: Ship velocity in units of c
            bubble_radius: Warp bubble radius (m)
            wall_thickness: Bubble wall thickness (m)
        
        Returns:
            Dictionary with energy density and total mass requirements
        """
        velocity_factor = (warp_velocity)**2
        
        # Energy density at bubble wall (most negative)
        # Approximation: ∂²f/∂r² ≈ 1/σ² where σ is wall thickness
        energy_density = -velocity_factor / (8 * np.pi * self.G * wall_thickness**2)
        
        # Total exotic matter mass
        # Rough estimate: integrate over bubble wall volume
        wall_volume = 4 * np.pi * bubble_radius**2 * wall_thickness
        total_mass = energy_density * wall_volume
        
        # Alternative estimate using scaling
        mass_scale = 4 * np.pi * bubble_radius**2 * velocity_factor / (self.G * wall_thickness)
        
        return {
            'energy_density': energy_density,  # J/m³
            'total_mass': total_mass,          # kg (negative)
            'mass_scale_estimate': -mass_scale, # kg (negative)
            'jupiter_masses': total_mass / 1.898e27,  # In Jupiter masses
            'wall_volume': wall_volume         # m³
        }
    
    def stability_analysis(self, mass_ratio: float, separation: float) -> Dict[str, bool]:
        """
        Analyze stability of negative mass configurations.
        
        Args:
            mass_ratio: m_neg / m_pos (negative)
            separation: Initial separation
        
        Returns:
            Dictionary with stability indicators
        """
        results = {
            'runaway_motion': False,
            'bounded_orbit': False,
            'constant_separation': False,
            'energy_positive': False
        }
        
        if mass_ratio < 0:  # Opposite sign masses
            results['runaway_motion'] = True
            
            if abs(mass_ratio) == 1.0:  # Equal magnitude
                results['constant_separation'] = True
            
            # Energy is positive for runaway pairs
            results['energy_positive'] = True
        
        elif mass_ratio > 0:  # Same sign masses
            results['bounded_orbit'] = True
        
        return results