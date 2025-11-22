"""Scalar and vector field dynamics."""

import numpy as np
from typing import Tuple, Dict, Optional
from ..utils.constants import c, G, hbar

class ScalarField:
    """
    Simulate scalar field φ(x, t) on 3D grid.
    
    Klein-Gordon equation:
    ∂²φ/∂t² - c²∇²φ + m²c⁴φ/ℏ² = 0
    
    For massless field (m=0):
    ∂²φ/∂t² = c²∇²φ  (wave equation)
    """
    
    def __init__(self, grid_size: Tuple[int, int, int],
                 grid_spacing: float,
                 mass: float = 0.0,
                 speed: float = 1.0):
        """
        Args:
            grid_size: (Nx, Ny, Nz) grid dimensions
            grid_spacing: Physical distance between grid points
            mass: Field mass (for massive scalar field)
            speed: Wave propagation speed (default: 1.0, or c)
        """
        self.grid_size = grid_size
        self.dx = grid_spacing
        self.m = mass
        self.c = speed
        
        # Field arrays
        self.field = np.zeros(grid_size)
        self.field_dot = np.zeros(grid_size)  # ∂φ/∂t
        self.field_prev = np.zeros(grid_size)  # For leapfrog integration
        
        # Frequency for massive field
        self.omega = mass * speed**2 / hbar if mass > 0 else 0.0
    
    def laplacian(self, field: Optional[np.ndarray] = None) -> np.ndarray:
        """
        Compute ∇²φ using finite differences.
        
        ∇²φ ≈ (φ[i+1,j,k] + φ[i-1,j,k] + ... - 6*φ[i,j,k]) / dx²
        """
        if field is None:
            field = self.field
        
        laplacian = np.zeros_like(field)
        
        # X direction
        laplacian[1:-1, :, :] += field[2:, :, :] - 2*field[1:-1, :, :] + field[:-2, :, :]
        
        # Y direction  
        laplacian[:, 1:-1, :] += field[:, 2:, :] - 2*field[:, 1:-1, :] + field[:, :-2, :]
        
        # Z direction
        laplacian[:, :, 1:-1] += field[:, :, 2:] - 2*field[:, :, 1:-1] + field[:, :, :-2]
        
        return laplacian / self.dx**2
    
    def update(self, dt: float):
        """
        Time evolution using Klein-Gordon equation.
        
        ∂²φ/∂t² = c²∇²φ - (mc²/ℏ)²φ
        
        Discretize:
        φⁿ⁺¹ = 2φⁿ - φⁿ⁻¹ + dt²*(c²∇²φⁿ - ω²φⁿ)
        where ω = mc²/ℏ
        """
        # Compute Laplacian
        lap = self.laplacian()
        
        # Klein-Gordon equation
        acceleration = self.c**2 * lap - self.omega**2 * self.field
        
        # Leapfrog integration
        field_new = 2*self.field - self.field_prev + dt**2 * acceleration
        
        # Update fields
        self.field_prev = self.field.copy()
        self.field = field_new
        
        # Update time derivative (for energy calculation)
        self.field_dot = (self.field - self.field_prev) / dt
    
    def add_source(self, position: np.ndarray, amplitude: float, width: float = 1.0):
        """Add Gaussian wave packet."""
        nx, ny, nz = self.grid_size
        
        # Create coordinate arrays
        x = np.arange(nx) * self.dx
        y = np.arange(ny) * self.dx
        z = np.arange(nz) * self.dx
        
        X, Y, Z = np.meshgrid(x, y, z, indexing='ij')
        
        # Distance from source
        r_sq = (X - position[0])**2 + (Y - position[1])**2 + (Z - position[2])**2
        
        # Gaussian profile
        gaussian = amplitude * np.exp(-r_sq / (2 * width**2))
        
        self.field += gaussian
    
    def energy_density(self) -> np.ndarray:
        """
        Field energy density.
        
        ρ = (1/2)*(∂φ/∂t)² + (c²/2)*(∇φ)² + (1/2)*(mc²/ℏ)²φ²
        """
        # Kinetic term
        kinetic = 0.5 * self.field_dot**2
        
        # Gradient term
        grad_x = np.gradient(self.field, self.dx, axis=0)
        grad_y = np.gradient(self.field, self.dx, axis=1)
        grad_z = np.gradient(self.field, self.dx, axis=2)
        gradient_sq = grad_x**2 + grad_y**2 + grad_z**2
        gradient_term = 0.5 * self.c**2 * gradient_sq
        
        # Mass term
        mass_term = 0.5 * self.omega**2 * self.field**2
        
        return kinetic + gradient_term + mass_term
    
    def total_energy(self) -> float:
        """Total field energy."""
        energy_density = self.energy_density()
        return np.sum(energy_density) * self.dx**3

class GravitationalWave:
    """
    Simulate gravitational wave propagation.
    
    Linearized Einstein equations:
    ∂²hμν/∂t² - c²∇²hμν = -16πG/c⁴ * Tμν
    
    where hμν = metric perturbation
    """
    
    def __init__(self, grid_size: Tuple[int, int, int], grid_spacing: float):
        self.grid_size = grid_size
        self.dx = grid_spacing
        
        # Metric perturbations (only + and × polarizations)
        self.h_plus = np.zeros(grid_size)
        self.h_cross = np.zeros(grid_size)
        
        # Time derivatives
        self.h_plus_dot = np.zeros(grid_size)
        self.h_cross_dot = np.zeros(grid_size)
        
        # Previous values for integration
        self.h_plus_prev = np.zeros(grid_size)
        self.h_cross_prev = np.zeros(grid_size)
    
    def quadrupole_source(self, position: np.ndarray, 
                         quadrupole_moment: np.ndarray,
                         distance: float) -> Tuple[float, float]:
        """
        GW strain from quadrupole formula.
        
        h ≈ (2G/c⁴r) * d²I/dt²
        where I = quadrupole moment tensor
        """
        if distance == 0:
            return 0.0, 0.0
        
        # Simplified: assume Ixx and Ixy components
        I_xx_ddot = quadrupole_moment[0, 0]  # d²Ixx/dt²
        I_xy_ddot = quadrupole_moment[0, 1]  # d²Ixy/dt²
        
        strain_factor = 2 * G / (c**4 * distance)
        
        h_plus = strain_factor * (I_xx_ddot - quadrupole_moment[1, 1])
        h_cross = strain_factor * 2 * I_xy_ddot
        
        return h_plus, h_cross
    
    def update(self, dt: float):
        """Update gravitational wave propagation."""
        # Compute Laplacians
        lap_plus = self._laplacian(self.h_plus)
        lap_cross = self._laplacian(self.h_cross)
        
        # Wave equation: ∂²h/∂t² = c²∇²h
        accel_plus = c**2 * lap_plus
        accel_cross = c**2 * lap_cross
        
        # Leapfrog integration
        h_plus_new = 2*self.h_plus - self.h_plus_prev + dt**2 * accel_plus
        h_cross_new = 2*self.h_cross - self.h_cross_prev + dt**2 * accel_cross
        
        # Update
        self.h_plus_prev = self.h_plus.copy()
        self.h_cross_prev = self.h_cross.copy()
        self.h_plus = h_plus_new
        self.h_cross = h_cross_new
        
        # Update time derivatives
        self.h_plus_dot = (self.h_plus - self.h_plus_prev) / dt
        self.h_cross_dot = (self.h_cross - self.h_cross_prev) / dt
    
    def _laplacian(self, field: np.ndarray) -> np.ndarray:
        """Compute Laplacian using finite differences."""
        laplacian = np.zeros_like(field)
        
        # X direction
        laplacian[1:-1, :, :] += field[2:, :, :] - 2*field[1:-1, :, :] + field[:-2, :, :]
        
        # Y direction  
        laplacian[:, 1:-1, :] += field[:, 2:, :] - 2*field[:, 1:-1, :] + field[:, :-2, :]
        
        # Z direction
        laplacian[:, :, 1:-1] += field[:, :, 2:] - 2*field[:, :, 1:-1] + field[:, :, :-2]
        
        return laplacian / self.dx**2
    
    def strain_at_point(self, position: np.ndarray) -> Tuple[float, float]:
        """Get strain at specific position."""
        # Convert position to grid indices
        i = int(position[0] / self.dx)
        j = int(position[1] / self.dx)
        k = int(position[2] / self.dx)
        
        # Check bounds
        if (0 <= i < self.grid_size[0] and 
            0 <= j < self.grid_size[1] and 
            0 <= k < self.grid_size[2]):
            return self.h_plus[i, j, k], self.h_cross[i, j, k]
        else:
            return 0.0, 0.0
    
    def add_binary_source(self, position: np.ndarray, 
                         mass1: float, mass2: float,
                         separation: float, frequency: float,
                         time: float):
        """Add gravitational wave from binary system."""
        # Reduced mass and total mass
        mu = mass1 * mass2 / (mass1 + mass2)
        M = mass1 + mass2
        
        # Orbital velocity
        v_orb = 2 * np.pi * frequency * separation
        
        # Quadrupole moment (simplified)
        I_ddot = mu * separation**2 * (2 * np.pi * frequency)**2
        
        # Distance from source (simplified - use distance to grid center)
        center = np.array(self.grid_size) * self.dx / 2
        distance = np.linalg.norm(position - center)
        
        if distance > 0:
            # Strain amplitude
            h_0 = 4 * G * I_ddot / (c**4 * distance)
            
            # Add oscillating source
            phase = 2 * np.pi * frequency * time
            
            # Convert position to grid indices
            i = int(position[0] / self.dx)
            j = int(position[1] / self.dx)
            k = int(position[2] / self.dx)
            
            if (0 <= i < self.grid_size[0] and 
                0 <= j < self.grid_size[1] and 
                0 <= k < self.grid_size[2]):
                
                self.h_plus[i, j, k] += h_0 * np.cos(2 * phase)
                self.h_cross[i, j, k] += h_0 * np.sin(2 * phase)